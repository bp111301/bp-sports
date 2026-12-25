"""Finite, offline calibration diagnostics; never promote already exposed data."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
import json,hashlib,time,argparse
from pathlib import Path
import numpy as np,pandas as pd,joblib
from scipy.optimize import minimize_scalar
from scipy.special import expit,logit
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression
SEED=20261216
MODELS={'NFL':'NFL V4 first','CFB':'CFB V1 first','NBA':'NBA displayed primary','NHL':'NHL reference_control','CBB':'CBB V1 candidate'}
PAIRS={'NFL':('NFL V4 first','NFL final saved ledger'),'CFB':('CFB V1 first','CFB final receipt'),'NBA':('NBA paired control','NBA availability'),'NHL':('NHL goalie team_control','NHL goalie confirmed_goalie')}
EXCLUDE={'401869534','401920567','401929280'}
def features(p,kind):
 p=np.clip(np.asarray(p),1e-6,1-1e-6)
 return np.column_stack((np.log(p),-np.log1p(-p))) if kind=='beta' else logit(p).reshape(-1,1)
def fit(p,y,kind):
 if kind=='raw':return None
 if kind=='isotonic':return IsotonicRegression(out_of_bounds='clip').fit(p,y)
 if kind=='temperature':return float(minimize_scalar(lambda t:metrics(y,expit(logit(np.clip(p,1e-6,1-1e-6))/t))['log_loss'],bounds=(.2,8),method='bounded').x)
 return LogisticRegression(C=1,random_state=SEED,max_iter=1000).fit(features(p,kind),y)
def predict(model,p,kind):
 if kind=='raw':return np.asarray(p)
 if kind=='temperature':return expit(logit(np.clip(p,1e-6,1-1e-6))/model)
 if kind=='isotonic':return model.predict(p)
 return model.predict_proba(features(p,kind))[:,1]
def metrics(y,p):
 y=np.asarray(y);p=np.asarray(p);q=np.clip(p,1e-15,1-1e-15);confidence=np.maximum(p,1-p);correct=(p>=.5)==y
 bins=np.minimum((confidence*10).astype(int),9);ece=sum(np.mean(bins==b)*abs(np.mean(confidence[bins==b])-np.mean(correct[bins==b])) for b in set(bins))
 return {'n':len(y),'accuracy':float(np.mean(correct)),'brier':float(np.mean((p-y)**2)),'log_loss':float(-np.mean(y*np.log(q)+(1-y)*np.log1p(-q))),'ece':float(ece),'mean_confidence':float(np.mean(confidence))}
def partitions(d):
 days=sorted(d.day.unique());a=max(1,int(len(days)*.6));b=max(a+1,int(len(days)*.8));return {'fit':d[d.day.isin(days[:a])],'validation':d[d.day.isin(days[a:b])],'final_diagnostic':d[d.day.isin(days[b:])]}
def uncertainty(d,p0,p1):
 # Resample whole UTC dates, retaining all games/revisions from each date.
 diff=pd.DataFrame({'day':d.day.to_numpy(),'accuracy':(((p1>=.5)==d.y.to_numpy()).astype(float)-((p0>=.5)==d.y.to_numpy()).astype(float)),'brier':(p1-d.y.to_numpy())**2-(p0-d.y.to_numpy())**2});groups=[v for _,v in diff.groupby('day')];rng=np.random.default_rng(SEED);samples=[]
 for _ in range(1000):
  sample=pd.concat([groups[i] for i in rng.integers(len(groups),size=len(groups))]);samples.append([sample.accuracy.mean(),sample.brier.mean()])
 bounds=np.quantile(samples,[.025,.975],axis=0);return {'resamples':1000,'block':'UTC game date','accuracy_delta_95ci':bounds[:,0].tolist(),'brier_delta_95ci':bounds[:,1].tolist(),'distinct_dates':len(groups)}
def main(source,output):
 out=Path(output);out.mkdir(parents=True,exist_ok=False);data=pd.read_csv(source);raw=Path(source).read_bytes();(out/'source.csv').write_bytes(raw)
 eligible=data[data.eligible & data.scored & data.valid_p].copy();eligible['start']=pd.to_datetime(eligible.start,utc=True,format="mixed");eligible['created']=pd.to_datetime(eligible.created,utc=True,format="mixed");eligible=eligible[(eligible.created<eligible.start)&~eligible.game_id.isin(EXCLUDE)].copy();eligible['day']=eligible.start.dt.strftime('%Y-%m-%d')
 manifest={'source_sha256':hashlib.sha256(raw).hexdigest(),'audit_cutoff':'2026-12-15T02:35:48Z','source_class':'Previously audited prospective records; calibration/revision outputs are retrospective diagnostics','seed':SEED,'quarantined_ids':sorted(EXCLUDE),'qualification':'Not eligible: prior outcome exposure and incomplete feature provenance; future prospective holdout required','calibrators':['raw','platt','isotonic','beta','temperature'],'split_rule':'60% earliest distinct UTC dates fit;20% validation;20% final diagnostic, no game/date crosses partitions','partitions':{}}
 for sport,name in MODELS.items():
  d=eligible[eligible.model==name].sort_values(['start','game_id']);parts=partitions(d);manifest['partitions'][sport]={k:{'ids':v.game_id.tolist(),'days':sorted(v.day.unique()),'n':len(v)} for k,v in parts.items()}
 # Commit full experiment/split choices to disk before fitting or scoring new models.
 (out/'registered_protocol.json').write_text(json.dumps(manifest,indent=2)+'\n')
 results=[];buckets=[];predictions=[];revision=[]
 for sport,name in MODELS.items():
  d=eligible[eligible.model==name].sort_values(['start','game_id']);parts=partitions(d);train,val,test=[parts[k] for k in ('fit','validation','final_diagnostic')];attempts=[];fitted={}
  for kind in manifest['calibrators']:
   start=time.perf_counter();model=fit(train.p.to_numpy(),train.y.to_numpy(),kind);elapsed=time.perf_counter()-start;vp=predict(model,val.p.to_numpy(),kind);attempts.append({'kind':kind,'validation':metrics(val.y,vp),'fit_seconds':elapsed});fitted[kind]=model
  selected=min(attempts,key=lambda a:a['validation']['log_loss'])['kind']
  (out/(sport+'_selection.json')).write_text(json.dumps({'selected':selected,'attempts':attempts,'locked_before_final_evaluation':True},indent=2)+'\n')
  joblib.dump({'kind':selected,'model':fitted[selected],'feature':'archived raw home probability','fit_game_ids':train.game_id.tolist(),'research_only':True},out/(sport+'_calibrator.joblib'))
  for kind in manifest['calibrators']:
   pp=predict(fitted[kind],test.p.to_numpy(),kind);row={'sport':sport,'candidate_id':f'phase2-cal-{sport.lower()}-{kind}-20261216-v1','method':kind,'selected_on_validation':kind==selected,'classification':'reused-label retrospective calibration diagnostic','coverage':len(test)/len(test),'metrics':metrics(test.y,pp),'raw_metrics':metrics(test.y,test.p),'uncertainty':uncertainty(test,test.p.to_numpy(),pp),'qualification':'not qualified'};results.append(row)
   if kind in ('raw',selected):
    for i,(_,r) in enumerate(test.iterrows()):predictions.append({'sport':sport,'game_id':r.game_id,'day':r.day,'method':kind,'p':float(pp[i]),'y':int(r.y),'partition':'final_diagnostic'})
    conf=np.maximum(pp,1-pp);correct=(pp>=.5)==test.y.to_numpy()
    for lo,hi in [(0.5,.6),(.6,.7),(.7,.8),(.8,.9),(.9,1.0000001)]:
     ix=(conf>=lo)&(conf<hi);buckets.append({'sport':sport,'method':kind,'lower':lo,'upper':min(hi,1),'n':int(ix.sum()),'accuracy':float(correct[ix].mean()) if ix.any() else None,'mean_confidence':float(conf[ix].mean()) if ix.any() else None})
  # Calibration slope/intercept are diagnostic fits on final predictions, never used for selection/serving.
  pp=predict(fitted[selected],test.p.to_numpy(),selected)
  if len(np.unique(test.y))==2:
   diagnostic=LogisticRegression(C=1e6,max_iter=1000).fit(features(pp,'platt'),test.y);results[-1]['selected_final_calibration_diagnostic']={'slope':float(diagnostic.coef_[0,0]),'intercept':float(diagnostic.intercept_[0]),'descriptive_only':True}
 for sport,(initial,last) in PAIRS.items():
  a=eligible[eligible.model==initial];b=eligible[eligible.model==last];paired=a.merge(b,on=['game_id','sport','home','away','start','y','day'],suffixes=('_initial','_last'));paired=paired[paired.created_last>=paired.created_initial].sort_values(['start','game_id']);parts=partitions(paired);val=parts['validation'];test=parts['final_diagnostic'];policies={'no_change':lambda d:d.p_initial.to_numpy(),'full_refresh':lambda d:d.p_last.to_numpy(),'blend_half':lambda d:(d.p_initial+d.p_last).to_numpy()/2,'flip_threshold_002':lambda d:np.where(abs(d.p_last-.5)>=.02,d.p_last,d.p_initial),'flip_threshold_005':lambda d:np.where(abs(d.p_last-.5)>=.05,d.p_last,d.p_initial)}
  choice=min(policies,key=lambda k:metrics(val.y,policies[k](val))['log_loss']);lock={'selected':choice,'split':{k:v.game_id.tolist() for k,v in parts.items()},'matching':'game ID, ordered teams, kickoff, outcome; latest capture not earlier than first; both saved before kickoff','kind':'paired alternative model policy' if sport in ('NBA','NHL') else 'paired saved pregame captures'};(out/(sport+'_revision_protocol.json')).write_text(json.dumps(lock,indent=2)+'\n')
  base=test.p_initial.to_numpy()
  for k,fn in policies.items():
   pp=fn(test);flip=(base>=.5)!=(pp>=.5);correct0=(base>=.5)==test.y.to_numpy();correct1=(pp>=.5)==test.y.to_numpy();revision.append({'sport':sport,'policy':k,'selected_on_validation':k==choice,'n':len(test),'matched_eligible_total':len(paired),'metrics':metrics(test.y,pp),'raw_metrics':metrics(test.y,base),'flip_count':int(flip.sum()),'helpful':int((flip&correct1&~correct0).sum()),'harmful':int((flip&correct0&~correct1).sum()),'uncertainty':uncertainty(test,base,pp),'classification':'retrospective reused audit labels; feature source timing not re-established; not prospective strategy evidence'})
 for name,obj in [('calibration_results',results),('revision_results',revision),('confidence_buckets',buckets)]: (out/(name+'.json')).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
 pd.DataFrame(predictions).to_csv(out/'calibration_predictions.csv',index=False)
 hashes={str(f.relative_to(out)):hashlib.sha256(f.read_bytes()).hexdigest() for f in out.iterdir() if f.is_file()};(out/'artifact_manifest.json').write_text(json.dumps(hashes,indent=2)+'\n');print(json.dumps({'output':str(out),'calibration_attempts':len(results),'revision_attempts':len(revision)}))
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--source',required=True);parser.add_argument('--output',required=True);a=parser.parse_args();main(a.source,a.output)
