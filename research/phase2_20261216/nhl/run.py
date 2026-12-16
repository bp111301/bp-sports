"""Finite NHL offline research; never changes any production forecast/model."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import sys,json,hashlib,time,platform
from pathlib import Path
import importlib.util
import numpy as np,pandas as pd,joblib
from sklearn.base import clone
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier,RandomForestClassifier
from sklearn.metrics import accuracy_score,brier_score_loss,log_loss
ROOT=Path(__file__).resolve().parents[3]
s=importlib.util.spec_from_file_location('legacy_nhl',ROOT/'research/challengers_20261028/nhl.py');old=importlib.util.module_from_spec(s);s.loader.exec_module(old)
SEED=20261216

def metrics(y,p):
 p=np.asarray(p);y=np.asarray(y);bins=np.minimum((p*10).astype(int),9);ece=sum(np.mean(bins==b)*abs(p[bins==b].mean()-y[bins==b].mean()) for b in set(bins));return dict(n=len(y),accuracy=float(accuracy_score(y,p>=.5)),brier=float(brier_score_loss(y,p)),log_loss=float(log_loss(y,p,labels=[0,1])),ece=float(ece),probability_min=float(p.min()),probability_max=float(p.max()))
def logistic():return Pipeline([('impute',SimpleImputer(strategy='median',add_indicator=True)),('scale',StandardScaler()),('model',LogisticRegression(C=.1,max_iter=1000,random_state=SEED))])
def valid_identity(home,away):
 try:return int(home)>0 and int(away)>0 and int(home)!=int(away)
 except (TypeError,ValueError):return False
def predict_safe(model,base_model,x,features,base_features):
 if not set(features)<=set(x):raise ValueError('feature schema missing')
 z=x[features].copy();z=z.mask(~np.isfinite(z) | (z.abs()>10000));ok=z.notna().all(axis=1);p=base_model.predict_proba(x[base_features])[:,1];
 if ok.any():p[ok]=model.predict_proba(z.loc[ok])[:,1]
 return p,~ok

def paired(y,a,b,dates):
 rng=np.random.default_rng(SEED);dates=np.asarray(dates);u=np.unique(dates);vals=[]
 for _ in range(1000):
  idx=np.concatenate([np.flatnonzero(dates==v) for v in rng.choice(u,len(u),replace=True)]);vals.append([np.mean((b[idx]>=.5)==y[idx])-np.mean((a[idx]>=.5)==y[idx]),np.mean((b[idx]-y[idx])**2-(a[idx]-y[idx])**2)])
 return {'accuracy_delta':float(np.mean((b>=.5)==y)-np.mean((a>=.5)==y)),'brier_delta':float(np.mean((b-y)**2-(a-y)**2)),'date_block_bootstrap_95':np.quantile(vals,[.025,.975],axis=0).tolist(),'resamples':1000}

def main(source,out):
 out=Path(out);out.mkdir(parents=True,exist_ok=False)
 config={'id':'NHL_P2_20261216_V1','seed':SEED,'source':str(source),'train':'2018–19 through2021–22 for first window; expanding before each calibration season','calibration':['2022–23','2023–24'],'validation':['2023–24','2024–25'],'diagnostic_only':'2025–26 already exposed by earlier research; not untouched','final_holdout':'future prospective cohort, unavailable and unopened','selection':'lowest pooled validation Brier among finite families; ties log loss; no extra tuning','families':['home','coin','elo','base_logistic','all_logistic','no_special_teams','hist_gradient_boost','random_forest','guarded_logistic','platt_all_logistic'],'publication_time_limit':'Final official per-game records downloaded retrospectively; previous-day scores reconstructible, source publication receipts not archived. Offline results are conditional point-in-time reconstruction, not prospective proof.'}
 (out/'config.json').write_text(json.dumps(config,indent=2)+'\n')
 t=old.adv.load_team_stats(source);d=old.historical_games(t)
 # Reject duplicate identities and any same-team same-date games to enforce a full-day embargo.
 assert not t.duplicated(['season','gameId','teamId']).any()
 assert not t.duplicated(['season','teamId','gameDate']).any()
 assert all(valid_identity(r.home_id,r.away_id) for r in d.itertuples())
 bx=old.base.build_features(d);x,af=old.adv.attach(d,bx,t,20);bf=old.base.FEATURES;features=bf+af;no_special=[f for f in features if 'pp_rate' not in f and 'pk_rate' not in f]
 manifests=[{'path':str(f),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in sorted(Path(source).glob('*.csv'))]
 (out/'source_manifest.json').write_text(json.dumps(manifests,indent=2)+'\n')
 allrows=[];attempts=[];saved={};robust=[]
 for val,cal in [('20232024','20222023'),('20242025','20232024')]:
  tr=d.season.lt(cal);ca=d.season.eq(cal);te=d.season.eq(val);y=d.loc[tr,'home_win'];yc=d.loc[ca,'home_win'];yt=d.loc[te,'home_win'].to_numpy();mods={}
  choices={'base_logistic':(logistic(),bf),'all_logistic':(logistic(),features),'no_special_teams':(logistic(),no_special),'hist_gradient_boost':(HistGradientBoostingClassifier(max_iter=80,max_leaf_nodes=7,l2_regularization=10,learning_rate=.05,random_state=SEED),features),'random_forest':(Pipeline([('impute',SimpleImputer(strategy='median',add_indicator=True)),('model',RandomForestClassifier(n_estimators=80,max_depth=5,min_samples_leaf=30,n_jobs=1,random_state=SEED))]),features)}
  probs={'home':np.ones(sum(te)),'coin':np.full(sum(te),.5),'elo':1/(1+10**(-(x.loc[te,'elo_diff'].to_numpy()+35)/400))}
  for name,(model,cols) in choices.items():
   start=time.perf_counter();model.fit(x.loc[tr,cols],y);secs=time.perf_counter()-start;start=time.perf_counter();probs[name]=model.predict_proba(x.loc[te,cols])[:,1];infer=(time.perf_counter()-start)/sum(te);mods[name]=model;attempts.append(dict(window=val,candidate=name,features=cols,train_n=int(sum(tr)),calibration_n=int(sum(ca)),test_n=int(sum(te)),train_seconds=secs,inference_seconds_per_game=infer))
  model=mods['all_logistic'];pc=model.predict_proba(x.loc[ca,features])[:,1];platt=LogisticRegression(C=1,random_state=SEED).fit(np.log(pc/(1-pc)).reshape(-1,1),yc);q=probs['all_logistic'];probs['platt_all_logistic']=platt.predict_proba(np.log(q/(1-q)).reshape(-1,1))[:,1];probs['guarded_logistic'],fallback=predict_safe(model,mods['base_logistic'],x.loc[te],features,bf)
  for name,p in probs.items():
   for i,v in zip(d.index[te],p):allrows.append(dict(game_id=int(d.at[i,'game_id']),date=str(d.at[i,'game_date'].date()),season=val,home_win=int(d.at[i,'home_win']),candidate=name,probability=float(v)))
  if val=='20242025':
   saved={'models':mods,'calibrator':platt,'features':features,'base_features':bf,'no_special':no_special,'training_max_season':str(d.loc[tr,'season'].max()),'calibration_season':cal}
   clean=probs['guarded_logistic']
   for incident,cols in [('missing_power_play',[f for f in af if 'pp_rate' in f]),('missing_penalty_kill',[f for f in af if 'pk_rate' in f]),('missing_recent',af),('seattle_pp_incident',[f for f in af if 'pp_rate' in f]),('extreme_features',af)]:
    z=x.loc[te].copy();z[cols]=1e20 if incident=='extreme_features' else np.nan;p,fb=predict_safe(model,mods['base_logistic'],z,features,bf);robust.append(dict(incident=incident,blocked=False,fallback_games=int(sum(fb)),max_probability_change=float(np.max(abs(p-clean))),finite=bool(np.isfinite(p).all()),**metrics(yt,p)))
   robust += [{'incident':k,'blocked':True,'reason':v} for k,v in [('invalid_team_identity','Canonical home and away must differ and be verified'),('stale_input','No timestamp receipt: live acceptance blocked'),('partial_source_failure','Missing required source snapshot: no confidence claim'),('unknown_goalie','Goalie-aware family blocked; team-only model makes no goalie claim')]]
 pred=pd.DataFrame(allrows);pred.to_csv(out/'validation_predictions.csv.gz',index=False,compression='gzip');scores=[]
 for name,g in pred.groupby('candidate'):
  scores.append(dict(candidate=name,**metrics(g.home_win,g.probability),by_season=[dict(season=s,**metrics(v.home_win,v.probability)) for s,v in g.groupby('season')]))
 eligible=[s for s in scores if s['candidate'] not in ['home','coin','elo']];best=min(eligible,key=lambda s:(s['brier'],s['log_loss']))['candidate'];(out/'selection_lock.json').write_text(json.dumps({'selected':best,'basis':'pooled validation only','diagnostic_opened':False},indent=2)+'\n')
 # Reused 2025–26 diagnostic evaluated once after selection; old historical evidence, not a final holdout.
 tr=d.season.lt('20242025');ca=d.season.eq('20242025');te=d.season.eq('20252026');model=logistic();cols=features if best in ['all_logistic','guarded_logistic','platt_all_logistic'] else bf if best=='base_logistic' else no_special
 if best in ['hist_gradient_boost','random_forest']:model=clone(choices[best][0]);cols=features
 model.fit(x.loc[tr,cols],d.loc[tr,'home_win']);p=model.predict_proba(x.loc[te,cols])[:,1]
 if best=='platt_all_logistic':
  pc=model.predict_proba(x.loc[ca,cols])[:,1];calib=LogisticRegression(C=1).fit(np.log(pc/(1-pc)).reshape(-1,1),d.loc[ca,'home_win']);p=calib.predict_proba(np.log(p/(1-p)).reshape(-1,1))[:,1]
 base=logistic().fit(x.loc[tr,bf],d.loc[tr,'home_win']);control=base.predict_proba(x.loc[te,bf])[:,1]
 if best=='guarded_logistic':p,_=predict_safe(model,base,x.loc[te],features,bf)
 diag=d.loc[te,['game_id','game_date','season','home_win']].copy();diag['probability']=p;diag['base_logistic']=control;diag.to_csv(out/'reused_diagnostic_predictions.csv.gz',index=False,compression='gzip')
 joblib.dump(saved,out/'validation_models.joblib');joblib.dump({'model':model,'features':cols,'calibrator':locals().get('calib'),'candidate':best},out/'research_model.joblib')
 (out/'attempts.json').write_text(json.dumps(attempts,indent=2)+'\n');(out/'robustness.json').write_text(json.dumps(robust,indent=2)+'\n')
 result={'id':config['id'],'selected':best,'status':'research_only_not_qualified','untouched_holdout':None,'source_games':len(d),'validation_scores':scores,'diagnostic':{'classification':'reused_exposed_historical_not_untouched','selected':metrics(diag.home_win,p),'logistic_control':metrics(diag.home_win,control),'paired':paired(diag.home_win.to_numpy(),control,p,diag.game_date.astype(str).to_numpy())},'coverage':{'validation':1.0,'excluded_identity_rows':0,'source_time_receipts_verified':False},'blocked_families':{'goalie_aware':'No archived prediction-time confirmed/projected goalie receipts','xG_Corsi_Fenwick_GSAx':'No verified historical advanced source supplied'},'environment':{'python':platform.python_version(),'cpu_threads':1},'production_activated':False}
 (out/'results.json').write_text(json.dumps(result,indent=2)+'\n')
 hashes=[dict(path=str(f.relative_to(out)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in sorted(out.iterdir()) if f.is_file()];(out/'artifact_manifest.json').write_text(json.dumps(hashes,indent=2)+'\n');print(json.dumps({'selected':best,'diagnostic':result['diagnostic'],'validation':[(s['candidate'],s['accuracy'],s['brier']) for s in scores]}))
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
