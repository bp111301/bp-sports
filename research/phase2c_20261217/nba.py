"""Finite chronological NBA profile research; no target roster or availability inference."""
from __future__ import annotations
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(k,'1')
from pathlib import Path
from collections import defaultdict,deque
import json,hashlib,time,datetime
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss,log_loss
ROOT=Path(__file__).resolve().parents[2]; E=ROOT/'reports/bp_sports_2_0_phase2c/evidence/nba'; OUT=Path('/workspace/bp-phase2c-data/nba/profiles_v3')
BASE=['elo_diff','margin_diff','points_for_diff','points_against_diff','rest_diff','history_diff']
PLAYER=['pts36_diff','reb36_diff','ast36_diff','to36_diff','shoot_eff_diff']
ROT=['rotation_overlap_diff','concentration_diff','minute_missing_diff','roster_size_diff','profile_age_diff']
STATS=['minutes','points','rebounds','assists','turnovers','field_goals_attempted','free_throws_attempted']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def immutable_json(p,obj):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x') as f:json.dump(obj,f,indent=2,allow_nan=False);f.write('\n')
def load_sources():
 manifest=json.loads((ROOT/'reports/bp_sports_2_0_phase2b/evidence/nba/dataset_manifest.json').read_text());parts=[];sources=[]
 for r in manifest['source_receipts']:
  p=Path(r['local_path']);assert sha(p)==r['sha256'];d=pd.read_parquet(p);d=d[d.season_type.eq(2)&d.team_id.between(1,30)&d.opponent_team_id.between(1,30)].copy();parts.append(d);sources.append({'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size})
 d=pd.concat(parts,ignore_index=True)
 if d.duplicated(['game_id','athlete_id']).any():raise ValueError('duplicate/conflicting athlete-game')
 times=[]
 for v in d.game_date_time:
  t=pd.Timestamp(v)
  if t.tzinfo is None:raise ValueError('aware event time required')
  times.append(t.tz_convert('UTC'))
 d['time']=times;d['day']=d.time.dt.floor('D')
 games=[]
 for gid,g in d.groupby('game_id',sort=False):
  t=g[['season','team_id','opponent_team_id','home_away','team_score','opponent_team_score','time','day']].drop_duplicates()
  if len(t)!=2 or set(t.home_away)!={'home','away'}:raise ValueError('ambiguous game identity')
  h=t[t.home_away.eq('home')].iloc[0];a=t[t.home_away.eq('away')].iloc[0]
  if h.team_id!=a.opponent_team_id or a.team_id!=h.opponent_team_id or h.team_score!=a.opponent_team_score or a.team_score!=h.opponent_team_score or h.time!=a.time:raise ValueError('reciprocal teams/scores/clocks disagree')
  if h.team_score==a.team_score:raise ValueError('nonfinal tie unsupported')
  games.append({'game_id':int(gid),'season':int(h.season),'home':int(h.team_id),'away':int(a.team_id),'home_score':int(h.team_score),'away_score':int(a.team_score),'time':h.time,'day':h.day})
 return d,pd.DataFrame(games).sort_values(['day','time','game_id']),sources

def player_summary(profiles,last_team,season,team,day,population=None):
 """Prior observed associations only; shrink profiles toward prior observed population."""
 population=population or {'points':15.,'rebounds':5.,'assists':3.,'turnovers':2.,'eff':.5}
 rows=[]
 for (s,t,a),history in profiles.items():
  if s!=season or t!=team or last_team.get((s,a))!=t:continue
  age=(day-history[-1]['day']).total_seconds()/86400
  if age<=0:raise ValueError('target/same-day profile leakage')
  if age>14:continue
  arr={col:np.array([r[col] for r in history],dtype=float) for col in STATS};valid=np.isfinite(arr['minutes']);m=float(np.mean(arr['minutes'][valid])) if valid.any() else np.nan
  if np.isfinite(m) and m<0:raise ValueError('negative minutes')
  rates={}
  for col in ['points','rebounds','assists','turnovers']:
   ok=valid & np.isfinite(arr[col]);totalmin=float(arr['minutes'][ok].sum());count=int(ok.sum());rates[col]=(float(arr[col][ok].sum()/totalmin*36)*count+population[col]*5)/(count+5) if totalmin>0 else np.nan
  attempts=arr['field_goals_attempted']+.44*arr['free_throws_attempted'];ok=np.isfinite(attempts)&np.isfinite(arr['points']);den=float(attempts[ok].sum());n=int(ok.sum());rates['eff']=(float(arr['points'][ok].sum()/(2*den))*n+population['eff']*5)/(n+5) if den>0 else np.nan
  rows.append({'athlete':a,'minutes':m,'age':age,**rates})
 if not rows:return {k:np.nan for k in ['pts36','reb36','ast36','to36','shoot_eff','concentration','minute_missing','roster_size','profile_age']}
 w=np.array([r['minutes'] if np.isfinite(r['minutes']) else 0 for r in rows]);total=float(w.sum());result={'roster_size':len(rows),'minute_missing':sum(not np.isfinite(r['minutes']) for r in rows)/len(rows),'profile_age':float(np.mean([r['age'] for r in rows])),'concentration':float(np.sort(w)[-3:].sum()/total) if total else np.nan}
 for dst,src in [('pts36','points'),('reb36','rebounds'),('ast36','assists'),('to36','turnovers'),('shoot_eff','eff')]:
  values=np.array([r[src] for r in rows]);ok=np.isfinite(values);den=float(w[ok].sum());result[dst]=float((values[ok]*w[ok]).sum()/den) if den else np.nan
 return result

def build_features(players,games):
 ratings=defaultdict(lambda:1500.);hist=defaultdict(list);profiles=defaultdict(lambda:deque(maxlen=5));last_team={};last_rot={};previous_rot={};rows=[];lastseason=None;pending=[];population_sums=defaultdict(float)
 by_game={int(k):v for k,v in players.groupby('game_id',sort=False)}
 for day,slate in games.groupby('day',sort=True):
  ready=[g for g in pending if g.day<day-pd.Timedelta(days=1)]
  pending=[g for g in pending if g.day>=day-pd.Timedelta(days=1)]
  # Updates must be at least one full embargo day before cutoff.
  for g in ready:
   pred=1/(1+10**(-((ratings[g.home]-ratings[g.away])+65)/400));delta=20*(int(g.home_score>g.away_score)-pred);ratings[g.home]+=delta;ratings[g.away]-=delta
   for t,pf,pa in [(g.home,g.home_score,g.away_score),(g.away,g.away_score,g.home_score)]:hist[(int(g.season),t)].append({'day':g.day,'pf':pf,'pa':pa,'margin':pf-pa})
   pg=by_game[int(g.game_id)]
   for c in ['points','rebounds','assists','turnovers']:
    valid=pg.minutes.notna() & pg[c].notna();population_sums[c]+=float(pg.loc[valid,c].sum());population_sums[c+'_minutes']+=float(pg.loc[valid,'minutes'].sum())
   att=pg.field_goals_attempted+.44*pg.free_throws_attempted;valid=att.notna()&pg.points.notna();population_sums['eff_attempts']+=float(att[valid].sum());population_sums['eff_points']+=float(pg.loc[valid,'points'].sum())
   for t,group in pg.groupby('team_id'):
    key=(int(g.season),int(t));previous_rot[key]=last_rot.get(key,set());last_rot[key]=set(group.loc[group.minutes.notna()&group.minutes.gt(0),'athlete_id'].astype(int))
    for p in group.itertuples():
     a=int(p.athlete_id);last_team[(int(g.season),a)]=int(t);profiles[(int(g.season),int(t),a)].append({'day':g.day,**{c:float(getattr(p,c)) if pd.notna(getattr(p,c)) else np.nan for c in STATS}})
  population={}
  for c in ['points','rebounds','assists','turnovers']:
   den=population_sums[c+'_minutes'];population[c]=population_sums[c]/den*36 if den else {'points':15.,'rebounds':5.,'assists':3.,'turnovers':2.}[c]
  den=population_sums['eff_attempts'];population['eff']=population_sums['eff_points']/(2*den) if den else .5
  season=int(slate.season.iloc[0])
  if slate.season.nunique()!=1:raise ValueError('mixed season same day')
  if lastseason is not None and season!=lastseason:
   ratings=defaultdict(lambda:1500.,{k:1500+.75*(v-1500) for k,v in ratings.items()})
  lastseason=season
  for g in slate.itertuples():
   summaries={};teamfeatures={}
   for t in [g.home,g.away]:
    h=hist[(season,t)];recent=h[-10:];n=len(h);summaries[t]=player_summary(profiles,last_team,season,t,day,population)
    rot=last_rot.get((season,t),set());prev=previous_rot.get((season,t),set());summaries[t]['rotation_overlap']=len(rot&prev)/len(rot|prev) if rot|prev else np.nan
    teamfeatures[t]={'elo':ratings[t],'margin':sum(x['margin'] for x in recent)/(len(recent)+5),'points_for':sum(x['pf'] for x in recent)/(len(recent)+5),'points_against':sum(x['pa'] for x in recent)/(len(recent)+5),'rest':min(7,(day-h[-1]['day']).days) if h else np.nan,'history':n}
   row={'game_id':g.game_id,'season':season,'day':day,'event_time':g.time,'home':g.home,'away':g.away,'y':int(g.home_score>g.away_score),'source_cutoff':day,'roster_verified':False}
   for name in ['elo','margin','points_for','points_against','rest','history']:row[name+'_diff']=teamfeatures[g.home][name]-teamfeatures[g.away][name]
   for name in ['pts36','reb36','ast36','to36','shoot_eff','rotation_overlap','concentration','minute_missing','roster_size','profile_age']:row[name+'_diff']=summaries[g.home][name]-summaries[g.away][name]
   row['cold_start']=int(not hist[(season,g.home)] or not hist[(season,g.away)])
   row['prior_source_max_day']=max([x['day'] for t in [g.home,g.away] for x in hist[(season,t)]],default=pd.NaT)
   rows.append(row)
  pending.extend(slate.itertuples())
 z=pd.DataFrame(rows);valid=z.prior_source_max_day.notna();assert (z.loc[valid,'prior_source_max_day']<z.loc[valid,'day']-pd.Timedelta(days=1)).all();return z

def prob_metrics(y,p):
 y=np.asarray(y);p=np.asarray(p);pred=p>=.5;confidence=np.maximum(p,1-p);buckets=[];ece=0
 for lo,hi in zip(np.arange(.5,1,.1),np.arange(.6,1.1,.1)):
  mask=(confidence>=lo)&(confidence<hi if hi<1.001 else confidence<=1)
  n=int(mask.sum())
  if n:acc=float((pred[mask]==y[mask]).mean());conf=float(confidence[mask].mean());ece+=n/len(y)*abs(acc-conf);buckets.append({'low':float(lo),'high':min(1.,float(hi)),'n':n,'accuracy':acc,'mean_confidence':conf})
 logits=np.log(np.clip(p,1e-8,1-1e-8)/np.clip(1-p,1e-8,1));diag=LogisticRegression(C=1e6).fit(logits[:,None],y)
 return {'n':len(y),'wins':int((pred==y).sum()),'losses':int((pred!=y).sum()),'accuracy':float((pred==y).mean()),'brier':float(brier_score_loss(y,p)),'log_loss':float(log_loss(y,p,labels=[0,1])),'ece_5_confidence_bins':ece,'calibration_intercept_diagnostic':float(diag.intercept_[0]),'calibration_slope_diagnostic':float(diag.coef_[0,0]),'confidence_buckets':buckets,'min_probability':float(p.min()),'max_probability':float(p.max())}

def paired(y,base,cand,days):
 y=np.asarray(y);base=np.asarray(base);cand=np.asarray(cand);groups=pd.DatetimeIndex(pd.to_datetime(days)).strftime('%G-%V');unique=np.unique(groups);rng=np.random.default_rng(20261217);acc=[];brier=[];ll=[]
 for _ in range(500):
  ids=np.concatenate([np.where(groups==g)[0] for g in rng.choice(unique,len(unique),replace=True)]);acc.append(float(((cand[ids]>=.5)==y[ids]).mean()-((base[ids]>=.5)==y[ids]).mean()));brier.append(float(np.mean((cand[ids]-y[ids])**2-(base[ids]-y[ids])**2)));ll.append(float(log_loss(y[ids],cand[ids],labels=[0,1])-log_loss(y[ids],base[ids],labels=[0,1])))
 return {'accuracy_delta':float(((cand>=.5)==y).mean()-((base>=.5)==y).mean()),'accuracy_delta_ci95':np.quantile(acc,[.025,.975]).tolist(),'brier_delta':float(np.mean((cand-y)**2-(base-y)**2)),'brier_delta_ci95':np.quantile(brier,[.025,.975]).tolist(),'log_loss_delta':float(log_loss(y,cand,labels=[0,1])-log_loss(y,base,labels=[0,1])),'log_loss_delta_ci95':np.quantile(ll,[.025,.975]).tolist(),'method':'500 paired UTC-week cluster bootstrap; repeated teams across weeks remain a limitation'}

def fit_model(train,cal,features):
 model=make_pipeline(SimpleImputer(strategy='median',add_indicator=True),StandardScaler(),LogisticRegression(C=.1,max_iter=1000,random_state=20261217));model.fit(train[features],train.y)
 logits=model.decision_function(cal[features]);platt=LogisticRegression(C=1,max_iter=1000).fit(logits[:,None],cal.y);return model,platt

def apply(model,platt,frame,features):
 raw=model.predict_proba(frame[features])[:,1];logit=model.decision_function(frame[features]);return raw,platt.predict_proba(logit[:,None])[:,1]

def lock_model(model,platt,features,path):
 imp,sc,lr=model.steps[0][1],model.steps[1][1],model.steps[2][1]
 spec={'version':path.stem,'features':features,'imputation_statistics':imp.statistics_.tolist(),'missing_indicator_features':imp.indicator_.features_.tolist(),'scaler_mean':sc.mean_.tolist(),'scaler_scale':sc.scale_.tolist(),'coefficients':lr.coef_[0].tolist(),'intercept':float(lr.intercept_[0]),'platt_coefficient':float(platt.coef_[0,0]),'platt_intercept':float(platt.intercept_[0]),'output':'home win probability','roster_policy':'prior observed association <=14days; not verified pregame roster','eligibility':'L2 development only; gate B not passed'};immutable_json(path,spec)

def main():
 start=time.perf_counter();OUT.mkdir(parents=True,exist_ok=True);assert not any(OUT.iterdir()),'choose a new immutable output version';players,games,sources=load_sources();z=build_features(players,games);z.to_parquet(OUT/'game_features.parquet',index=False)
 immutable_json(E/'dataset_manifest_v3.json',{'sources':sources,'features':{'path':str(OUT/'game_features.parquet'),'sha256':sha(OUT/'game_features.parquet')},'feature_rows':len(z),'seasons':z.groupby('season').size().to_dict(),'cutoff':'Prior observations strictly earlier than cutoff UTC date minus 24h; full intervening UTC day embargoed','publication_verified':False,'code_sha256':sha(__file__),'protocol_sha256':sha(E/'protocol_v3.json'),'missingness':{c:float(z[c].isna().mean()) for c in BASE+PLAYER+ROT},'raw_minutes_missing_fraction':float(players.minutes.isna().mean()),'target_roster_used':False})
 results=[];preds=[];robust=[]
 for eval_season in [2024,2025]:
  previous=eval_season-1;days=sorted(z.loc[z.season.eq(previous),'day'].unique());split=days[int(.7*len(days))];train=z[(z.season<previous)|((z.season==previous)&(z.day<split))];cal=z[(z.season==previous)&(z.day>=split)];test=z[z.season.eq(eval_season)];fold={};foldpred={}
  for name,features in [('NBA-A',BASE),('NBA-B',BASE+PLAYER),('NBA-D',BASE+PLAYER+ROT)]:
   fitstart=time.perf_counter();model,platt=fit_model(train,cal,features);fitsecs=time.perf_counter()-fitstart;inferstart=time.perf_counter();raw,calp=apply(model,platt,test,features);infersecs=time.perf_counter()-inferstart
   lock_model(model,platt,features,E/f'{name}_eval{eval_season}_locked_v3.json')
   record={'experiment':name,'evaluation_season':eval_season,'train_n':len(train),'calibration_n':len(cal),'evaluation_n':len(test),'train_last_day':train.day.max().isoformat(),'calibration_first_day':cal.day.min().isoformat(),'calibration_last_day':cal.day.max().isoformat(),'evaluation_first_day':test.day.min().isoformat(),'coverage':1.,'raw':prob_metrics(test.y,raw),'calibrated':prob_metrics(test.y,calp),'training_seconds':fitsecs,'inference_seconds':infersecs,'monthly':[]}
   for month,part in test.groupby(test.day.dt.strftime('%Y-%m')):
    ids=test.index.get_indexer(part.index);record['monthly'].append({'month':month,'raw':prob_metrics(part.y,raw[ids]) if part.y.nunique()==2 else {'n':len(part)},'calibrated':prob_metrics(part.y,calp[ids]) if part.y.nunique()==2 else {'n':len(part)}})
   fold[name]=record;foldpred[name]=(raw,calp)
   for idx,(r,p,q) in enumerate(zip(test.itertuples(),raw,calp)):preds.append({'game_id':r.game_id,'day':r.day.isoformat(),'season':eval_season,'home':r.home,'away':r.away,'y':r.y,'model':name,'p_raw':p,'p_calibrated':q})
   if name!='NBA-A':
    fallback=test.copy();fallback[PLAYER+ROT]=np.nan;fp,fc=apply(model,platt,fallback,features);robust.append({'experiment':name,'season':eval_season,'scenario':'all player/rotation inputs unavailable or stale; train-median plus missing indicators','coverage':1.,'raw':prob_metrics(test.y,fp),'calibrated':prob_metrics(test.y,fc),'probability_finite':bool(np.isfinite(fp).all() and np.isfinite(fc).all()),'mean_abs_raw_probability_change':float(np.abs(fp-raw).mean())})
  for name in fold:
   for kind,i in [('raw',0),('calibrated',1)]:fold[name][kind+'_paired_vs_control']=paired(test.y,foldpred['NBA-A'][i],foldpred[name][i],test.day)
   results.append(fold[name])
 pd.DataFrame(preds).to_csv(E/'predictions_v3.csv',index=False)
 immutable_json(E/'results_v3.json',{'results':results,'robustness':robust,'total_seconds':time.perf_counter()-start,'interpretation':'Constrained chronological historical development, never independent qualification. Prior-observed membership is not verified roster; no absence or causal player-impact claim. No shadow candidate qualifies pending input rights/timing/roster evidence.','blocked_experiments':{'NBA-C':'No independent pregame roster archive; actual target participants forbidden','NBA-E':'Injury names lack validated canonical crosswalk and publication/transition evidence','NBA-D-availability':'No known absences or fitted impact/minute-allocation labels; only prior observed role summaries tested'},'independent_holdout':None,'production_changes':False,'new_schedules':False})
 print(json.dumps([{'experiment':r['experiment'],'season':r['evaluation_season'],'accuracy':r['raw']['accuracy'],'brier':r['raw']['brier'],'log_loss':r['raw']['log_loss'],'paired':r['raw_paired_vs_control']} for r in results],indent=2))
if __name__=='__main__':main()
