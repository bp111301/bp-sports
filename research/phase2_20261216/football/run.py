"""Finite isolated football experiments; no writes outside new versioned outputs."""
from pathlib import Path
import os
for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[key]='1'
import json,hashlib,time,sys
import numpy as np,pandas as pd,joblib
from scipy.special import expit,logit
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent
OUT=HERE/'runs'/'football-v3-20261216';SEED=20261216

def metrics(y,p):
 y=np.asarray(y);p=np.clip(np.asarray(p),1e-12,1-1e-12);c=np.maximum(p,1-p);hit=(p>=.5)==y
 buckets=[]
 for lo in np.arange(.5,1,.1):
  m=(c>=lo)&(c<lo+.1+1e-12);buckets.append({'lower':round(float(lo),1),'n':int(m.sum()),'accuracy':float(hit[m].mean()) if m.any() else None,'confidence':float(c[m].mean()) if m.any() else None})
 return {'n':len(y),'accuracy':float(hit.mean()),'brier':float(np.mean((p-y)**2)),'log_loss':float(np.mean(-y*np.log(p)-(1-y)*np.log(1-p))),'ece':float(sum(b['n']*abs(b['accuracy']-b['confidence']) for b in buckets if b['n'])/len(y)),'buckets':buckets,'min_probability':float(p.min()),'max_probability':float(p.max())}
def fit(x,y):
 return make_pipeline(SimpleImputer(strategy='median',add_indicator=True,keep_empty_features=True),StandardScaler(),LogisticRegression(C=.01,max_iter=2000,random_state=SEED)).fit(x,y)
def interval(frame,p,control):
 groups=[g.index.to_numpy() for _,g in frame.reset_index(drop=True).groupby('block')];rng=np.random.default_rng(SEED);ds=[];y=frame.home_win.to_numpy()
 for _ in range(1000):
  ix=np.concatenate([groups[i] for i in rng.integers(0,len(groups),len(groups))]);ds.append([float(np.mean(((p[ix]>=.5)==y[ix]).astype(float)-((control[ix]>=.5)==y[ix]).astype(float))),float(np.mean((p[ix]-y[ix])**2-(control[ix]-y[ix])**2))])
 return {'accuracy_delta_ci95':np.quantile(np.array(ds)[:,0],[.025,.975]).tolist(),'brier_delta_ci95':np.quantile(np.array(ds)[:,1],[.025,.975]).tolist(),'resamples':1000,'unit':'game date or season-week block'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def aware_clock(value):
 t=pd.Timestamp(value)
 if pd.isna(t) or t.tzinfo is None:raise ValueError('Missing or naive clock')
 return t.tz_convert('UTC')
def true_flag(value):
 return str(value).strip().lower() in ('true','1','1.0','yes')
def validate_nfl_receipt(r,z,actual,required_features,saved_starts=()):
 gid=str(r.get('game_id',''));parts=gid.split('_')
 if len(parts)!=4 or not parts[0].isdigit() or not parts[1].isdigit():raise ValueError('Invalid canonical game ID')
 away,home=parts[2:]
 if away==home or (away,home)!=(str(z.away_team),str(z.home_team)):raise ValueError('Ordered ledger team identity mismatch')
 q=r.get('qb_evidence',{})
 for side,team in [('home',home),('away',away)]:
  state=q.get(side,{})
  if state.get('team')!=team:raise ValueError('QB evidence team identity mismatch')
  if true_flag(state.get('qb_review_required')):raise ValueError('QB input review required')
 if true_flag(z.get('qb_input_review_required')):raise ValueError('Ledger QB input review required')
 if actual and (actual.get('home_team'),actual.get('away_team'))!=(home,away):raise ValueError('Official ordered identity mismatch')
 capture=aware_clock(r.get('captured_at_utc'));cutoff=aware_clock(r.get('feature_cutoff_utc'));starts=[aware_clock(r.get('kickoff_utc'))]
 for value in saved_starts:
  if pd.notna(value) and str(value).strip():starts.append(aware_clock(value))
 if actual and actual.get('start_time_utc'):starts.append(aware_clock(actual['start_time_utc']))
 if cutoff>capture or capture>=min(starts):raise ValueError('Feature/capture kickoff boundary invalid')
 features=r.get('features',{})
 if not required_features or not set(required_features).issubset(features):raise ValueError('Required feature missing')
 try:values=np.array([features[k] for k in required_features],float)
 except (TypeError,ValueError):raise ValueError('Invalid feature values')
 if not np.isfinite(values).all() or r.get('missing_features'):raise ValueError('Missing or nonfinite feature snapshot')
 for key in ['v3','v4_adjusted']:
  prob=r.get('component_home_probabilities',{}).get(key)
  if prob is None or not np.isfinite(prob) or not 0<=prob<=1:raise ValueError('Invalid archived probability')
 return True

def main():
 if OUT.exists():raise RuntimeError('Immutable run path already exists')
 OUT.mkdir(parents=True);registry=[];manifest=[]
 def source(rel):
  p=ROOT/rel;manifest.append({'path':rel,'sha256':sha(p),'bytes':p.stat().st_size});return p
 # Cached OOF predictions and point-in-time QB matrix preserve existing results.
 f=pd.read_csv(source('research/cfb_qb_repair_20261028/results/features.csv.gz'));q=pd.read_csv(source('research/cfb_qb_repair_20261028/results/predictions.csv.gz'));b=source('research/cfb_qb_repair_20261028/results/temporal_boundaries.json.gz')
 import gzip
 bounds=json.loads(gzip.decompress(b.read_bytes()));
 checks=[]
 for r in bounds:
  target=pd.Timestamp(r['target_date'])
  for k in ['home_source_max_date','away_source_max_date']:
   if r.get(k):checks.append(pd.Timestamp(r[k])<target)
 assert all(checks),'Cached QB source is not strictly earlier'
 d=q[q.candidate.eq('control')].merge(f,on=['game_id','season'],validate='one_to_one');d=d[d.game_id.ne(401869534)].reset_index(drop=True);d['control_logit']=logit(np.clip(d.probability,1e-6,1-1e-6));features=[x for x in f.columns if x.startswith('qb_')];tr=d.season.le(2021);ca=d.season.eq(2022);va=d.season.eq(2023);te=d.season.ge(2024)
 split={s:dict(n=int(mask.sum()),ids_sha256=hashlib.sha256(','.join(d.loc[mask,'game_id'].astype(str)).encode()).hexdigest()) for s,mask in [('train',tr),('calibration',ca),('validation',va),('reused_final_diagnostic',te)]};(OUT/'cfb_split.json').write_text(json.dumps(split,indent=2))
 candidates={'archived_control':d.probability.to_numpy(),'always_home':np.full(len(d),1-1e-12),'coin':np.full(len(d),.5)};trained={}
 for name,cols in [('qb_all',['control_logit']+features),('qb_recent',['control_logit']+[x for x in features if 'recent3' in x]),('no_qb',['control_logit'])]:
  t=time.perf_counter();m=fit(d.loc[tr,cols],d.loc[tr,'home_win']);p=m.predict_proba(d[cols])[:,1];candidates[name]=p;trained[name]=(m,cols);registry.append({'sport':'CFB','candidate':name,'train_seconds':time.perf_counter()-t,'features':cols,'validation':metrics(d.loc[va,'home_win'],p[va])})
 selected=min(trained,key=lambda n:metrics(d.loc[va,'home_win'],candidates[n][va])['brier']);m,cols=trained[selected];joblib.dump(m,OUT/'cfb_research_selected.joblib')
 # Fit each calibration on separate2022, select on2023 only.
 raw=candidates[selected];platt=LogisticRegression(C=1,max_iter=1000).fit(logit(np.clip(raw[ca],1e-6,1-1e-6)).reshape(-1,1),d.loc[ca,'home_win']);iso=IsotonicRegression(out_of_bounds='clip').fit(raw[ca],d.loc[ca,'home_win']);candidates[selected+'_platt']=platt.predict_proba(logit(np.clip(raw,1e-6,1-1e-6)).reshape(-1,1))[:,1];candidates[selected+'_isotonic']=iso.predict(raw)
 joblib.dump(platt,OUT/'cfb_platt.joblib');joblib.dump(iso,OUT/'cfb_isotonic.joblib')
 chosen=min([selected,selected+'_platt',selected+'_isotonic'],key=lambda n:metrics(d.loc[va,'home_win'],candidates[n][va])['brier']);(OUT/'selection_lock.json').write_text(json.dumps({'CFB':chosen,'basis':'2023 validation Brier; final2024/25 unused in this choice','final_is_reused':True},indent=2))
 results={'CFB':{'split':split,'selected':chosen,'historical_status':'previously exposed diagnostic, not untouched','coverage':{'eligible':len(d),'evaluated':int(te.sum()),'ratio':1.0,'quarantine_game':'401869534 excluded; absent historical cohort'},'source_boundary_checks':len(checks),'models':{}}}
 rows=[]
 for name,p in candidates.items():
  stats=metrics(d.loc[te,'home_win'],p[te]);stats['accuracy_interpretation']='deterministic home at p=.5' if name=='coin' else 'winner threshold .5';stats['paired']=interval(d.loc[te].reset_index(drop=True),p[te],candidates['archived_control'][te]);results['CFB']['models'][name]=stats
  for r,prob in zip(d.loc[te].itertuples(),p[te]):rows.append({'sport':'CFB','candidate':name,'game_id':r.game_id,'block':r.block,'home_win':r.home_win,'p_home':prob,'evaluation':'reused2024_2025_diagnostic'})
 # Actual receipt features, canonical first capture, chronological sample.
 receipts=[json.loads(x) for x in source('data/nfl/audit/forecast_receipts.jsonl').read_text().splitlines() if x.strip()];ledger=pd.read_csv(source('data/ledger/prediction_ledger.csv'));final=ledger.dropna(subset=['actual_home_score','actual_away_score']).drop_duplicates('game_id',keep='last').set_index('game_id');rs=[];excluded=0;exclusions={};actual_games=json.loads(source('data/game_status.json').read_text()).get('games',{});required_features=list(receipts[0]['features'])
 for r in receipts:
  if r['game_id'] not in final.index:excluded+=1;exclusions['ungraded']=exclusions.get('ungraded',0)+1;continue
  z=final.loc[r['game_id']]
  try:validate_nfl_receipt(r,z,actual_games.get('NFL:'+r['game_id']),required_features,ledger.loc[ledger.game_id.eq(r['game_id']),'kickoff_utc'].dropna().tolist())
  except ValueError as err:
   excluded+=1;exclusions[str(err)]=exclusions.get(str(err),0)+1;continue
  if z.actual_home_score==z.actual_away_score:continue
  rs.append(dict(r['features'],game_id=r['game_id'],captured=r['captured_at_utc'],block=r['kickoff_utc'][:10],home_win=int(z.actual_home_score>z.actual_away_score),frozen=r['component_home_probabilities']['v4_adjusted'],v3=r['component_home_probabilities']['v3']))
 n=pd.DataFrame(rs).sort_values('captured').drop_duplicates('game_id').sort_values('block').reset_index(drop=True);dates=sorted(n.block.unique());cut1=dates[max(1,int(len(dates)*.6))];cut2=dates[max(2,int(len(dates)*.8))];nt=n.block.lt(cut1);nv=n.block.ge(cut1)&n.block.lt(cut2);ne=n.block.ge(cut2);nf=[x for x in receipts[0]['features'] if x in n];nc={'frozen':n.frozen.to_numpy(),'v3':n.v3.to_numpy(),'elo':expit(np.log(10)*(n.elo_rating_diff+55)/400).to_numpy(),'always_home':np.full(len(n),1-1e-12)}
 results['NFL']={'coverage':{'raw_receipts':len(receipts),'invalid_or_ungraded_receipts':excluded,'excluded_reasons':exclusions,'eligible_games':len(n),'final_diagnostic':int(ne.sum())},'splits':{'train':int(nt.sum()),'validation':int(nv.sum()),'reused_final_diagnostic':int(ne.sum()),'date_cutoffs':[cut1,cut2]},'historical_status':'tiny already exposed prospective outcomes reused retrospectively; no unexposed holdout','models':{}}
 for name,cols in [('full',nf),('drop_qb',[x for x in nf if not x.startswith('qb_')]),('drop_epa',[x for x in nf if 'epa' not in x])]:
  t=time.perf_counter();m=fit(n.loc[nt,cols],n.loc[nt,'home_win']);nc[name]=m.predict_proba(n[cols])[:,1];joblib.dump(m,OUT/('nfl_'+name+'.joblib'));registry.append({'sport':'NFL','candidate':name,'train_seconds':time.perf_counter()-t,'features':cols,'validation':metrics(n.loc[nv,'home_win'],nc[name][nv])})
 for name,p in nc.items():
  stats=metrics(n.loc[ne,'home_win'],p[ne]);stats['paired']=interval(n.loc[ne].reset_index(drop=True),p[ne],nc['frozen'][ne]);results['NFL']['models'][name]=stats
  for r,prob in zip(n.loc[ne].itertuples(),p[ne]):rows.append({'sport':'NFL','candidate':name,'game_id':r.game_id,'block':r.block,'home_win':r.home_win,'p_home':prob,'evaluation':'tiny_reused_prospective_diagnostic'})
 results['qualification']={'CFB':'not qualified; reused holdout and no robust improvement proof','NFL':'not qualified; small receipt cohort and no untouched holdout','bowl':'blocked; contemporaneous roster/optout history unavailable','market':'unavailable; no contemporaneous archived odds','offensive_line':'blocked; verified unit availability absent'}
 pd.DataFrame(rows).to_csv(OUT/'predictions.csv',index=False)
 for name,data in [('results',results),('experiments',registry),('sources',manifest)]: (OUT/(name+'.json')).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
 (OUT/'artifacts.json').write_text(json.dumps([{'file':str(p.relative_to(OUT)),'sha256':sha(p),'bytes':p.stat().st_size} for p in OUT.iterdir() if p.is_file()],indent=2)+'\n');print(json.dumps({s:{'n':results[s].get('coverage'),'models':{k:{x:v[x] for x in ['accuracy','brier','log_loss']} for k,v in results[s]['models'].items()}} for s in ['NFL','CFB']},indent=2))
if __name__=='__main__':main()
