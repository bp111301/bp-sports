"""Finite captured-feature research; no production writes or downloads."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ[k]='1'
import json,hashlib,subprocess,time
from pathlib import Path
import numpy as np,pandas as pd,joblib
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import accuracy_score,brier_score_loss,log_loss
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent /'run_v2';SEED=20261216

def metric(y,p):
 p=np.clip(p,1e-12,1-1e-12);return dict(n=len(y),accuracy=float(accuracy_score(y,p>=.5)),brier=float(brier_score_loss(y,p)),log_loss=float(log_loss(y,p,labels=[0,1])))
def validate_capture(record, actual_start):
    """Ordered identity plus timezone-aware capture strictly before both kickoffs."""
    def clock(value):
        t=pd.Timestamp(value)
        if t.tzinfo is None: raise ValueError('naive_timestamp')
        return t
    home=str(record.get('home_team_id',record.get('home_id','')))
    away=str(record.get('away_team_id',record.get('away_id','')))
    if not home or not away or home==away: raise ValueError('invalid_ordered_identity')
    capture=clock(record['created_at_utc']);start=clock(record['start_time_utc']);actual=clock(actual_start)
    if capture>=min(start,actual): raise ValueError('late_capture')
    if not np.isfinite(float(record['home_win_prob'])) or not 0<=float(record['home_win_prob'])<=1: raise ValueError('invalid_probability')
    return capture

def validate_pair(item):
    a,b=item['control'],item['challenger']
    for field in ('game_id','home_team_id','away_team_id','start_time_utc','created_at_utc'):
        if a.get(field)!=b.get(field): raise ValueError('paired_'+field+'_mismatch')
    if item.get('game_id')!=a.get('game_id'): raise ValueError('outer_game_id_mismatch')
    actual=a.get('verified_start_time_utc',a['start_time_utc'])
    for record in (a,b): validate_capture(record,actual)
    state=pd.Timestamp(item['feature_state_as_of_utc'])
    if state.tzinfo is None or state>pd.Timestamp(a['created_at_utc']): raise ValueError('future_feature_state')
    if a.get('actual_home_win')!=b.get('actual_home_win'): raise ValueError('paired_outcome_mismatch')
    return True

def run():
 OUT.mkdir(exist_ok=False);manifest=[dict(path=str(Path(__file__).relative_to(ROOT)),sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())]
 refs=json.loads((ROOT/'reports/bp_sports_2_0_phase2/evidence/pinned_refs.json').read_text())
 def load(branch,path):
  raw=subprocess.check_output(['git','show',refs[branch]+':'+path]);manifest.append(dict(ref=refs[branch],path=path,sha256=hashlib.sha256(raw).hexdigest()));s=raw.decode();return json.loads(s) if s.lstrip().startswith('[') else [json.loads(l) for l in s.splitlines() if l]
 nba=load('nba-v1-research','data/nba/prospective/predictions.jsonl');results={r['game_id']:r for r in load('nba-v1-research','data/nba/prospective/results.jsonl')};av={r['game_id']:r for r in load('nba-v2-challenger','data/nba/availability-shadow/predictions.jsonl')}
 cbb=load('cbb-v2-challenger','data/cbb/shadow/paired_ledger.json');datasets={};exclusions={}
 for sport,records in [('NBA',nba),('CBB',cbb)]:
  rows=[];exclude=[]
  for item in records:
   r=item if sport=='NBA' else item['control'];res=results.get(r['game_id'],{}) if sport=='NBA' else r
   if res.get('actual_home_win') not in [0,1]:exclude.append([r['game_id'],'pending_or_no_outcome']);continue
   if r['game_id'] in ('401920567','401929280'):exclude.append([r['game_id'],'identity_review']);continue
   start=pd.Timestamp(res.get('actual_start_time_utc',r.get('verified_start_time_utc',r['start_time_utc'])));capture=pd.Timestamp(r['created_at_utc'])
   try:
    validate_capture(r,start)
    if sport=='CBB':validate_pair(item)
   except (ValueError,KeyError) as error:
    exclude.append([r['game_id'],str(error)]);continue
   row=dict(game_id=r['game_id'],date=start.strftime('%Y-%m-%d'),y=res['actual_home_win'],frozen=r['home_win_prob'],**r['features'])
   row['existing_challenger']=item['challenger']['home_win_prob'] if sport=='CBB' else np.nan
   if sport=='NBA' and r['game_id'] in av:
    a=av[r['game_id']]
    if (pd.Timestamp(a['created_at_utc'])<start and str(a.get('home_id'))==str(r.get('home_id')) and str(a.get('away_id'))==str(r.get('away_id'))):row['existing_challenger']=a['candidate_probability']
   rows.append(row)
  datasets[sport]=pd.DataFrame(rows).sort_values(['date','game_id']).drop_duplicates('game_id');exclusions[sport]=exclude
 # Persist dates/IDs and algorithm list BEFORE fitting; final is reused diagnostic, not untouched.
 protocol={'seed':SEED,'final_evidence':'reused retrospective diagnostic; historical audit aggregate already exposed','families':['logistic_full','logistic_elo','logistic_no_rest','hist_boost'],'split':'unique days50%train20%calibration15%validation15%diagnostic','selection':'lowest validation Brier; no diagnostic tuning','future_untouched_holdout':'future prospective only; not opened'}
 splits={}
 for sport,d in datasets.items():
  days=sorted(d.date.unique());cuts=[days[int(len(days)*x)] for x in [.5,.7,.85]];splits[sport]={'cuts':cuts,'ids':{part:d.loc[mask,'game_id'].tolist() for part,mask in [('train',d.date<cuts[0]),('calibration',(d.date>=cuts[0])&(d.date<cuts[1])),('validation',(d.date>=cuts[1])&(d.date<cuts[2])),('diagnostic',d.date>=cuts[2])]}}
 (OUT/'protocol.json').write_text(json.dumps(dict(protocol=protocol,splits=splits),indent=2));comparisons=[];attempts=[];predictions=[];buckets=[];uncertainty=[]
 for sport,d in datasets.items():
  cuts=splits[sport]['cuts'];masks=[d.date<cuts[0],(d.date>=cuts[0])&(d.date<cuts[1]),(d.date>=cuts[1])&(d.date<cuts[2]),d.date>=cuts[2]];features=[c for c in d if c not in ['game_id','date','y','frozen','existing_challenger']];ys=[d.loc[m,'y'].to_numpy() for m in masks];models={};val={}
  for name in protocol['families']:
   cols=['elo_diff','home_advantage'] if name=='logistic_elo' else [c for c in features if name!='logistic_no_rest' or c not in ['rest_diff','b2b_diff']]
   estimator=HistGradientBoostingClassifier(max_iter=70,max_leaf_nodes=7,l2_regularization=10,random_state=SEED) if name=='hist_boost' else LogisticRegression(C=.1,max_iter=500,random_state=SEED)
   model=make_pipeline(SimpleImputer(add_indicator=True),StandardScaler(),estimator);t=time.perf_counter();model.fit(d.loc[masks[0],cols],ys[0]);cost=time.perf_counter()-t
   # calibrator fits only separate earlier calibration dates.
   pc=model.predict_proba(d.loc[masks[1],cols])[:,1];cal=LogisticRegression(C=.1,random_state=SEED).fit(np.log(np.clip(pc,1e-6,1-1e-6)/(1-np.clip(pc,1e-6,1-1e-6))).reshape(-1,1),ys[1]);models[name]=(model,cols,cal)
   pv=model.predict_proba(d.loc[masks[2],cols])[:,1];val[name]=metric(ys[2],pv)['brier'];attempts.append(dict(sport=sport,model=name,training_seconds=cost,validation=metric(ys[2],pv),features=cols))
  selected=min(val,key=val.get);model,cols,cal=models[selected];joblib.dump(dict(model=model,features=cols,calibrator=cal),OUT/f'{sport.lower()}_p2_captured_v2.joblib')
  part=d.loc[masks[3]];y=ys[3];raw=model.predict_proba(part[cols])[:,1];cp=cal.predict_proba(np.log(np.clip(raw,1e-6,1-1e-6)/(1-np.clip(raw,1e-6,1-1e-6))).reshape(-1,1))[:,1]
  ps={'frozen':part.frozen.to_numpy(),'always_home':np.ones(len(part)),'coin':np.full(len(part),.5),'elo_fixed':1/(1+10**(-(part.elo_diff.to_numpy()+65*part.home_advantage.to_numpy())/400)),selected:raw,selected+'_platt':cp}
  for name,p in ps.items():comparisons.append(dict(sport=sport,model=name,evidence='reused diagnostic',**metric(y,p)))
  pair=part.existing_challenger.notna();comparisons.extend([dict(sport=sport,model=name,evidence='same diagnostic archived paired cohort',**metric(y[pair],p[pair])) for name,p in [('paired_control',part.frozen.to_numpy()),('existing_challenger',part.existing_challenger.to_numpy())]])
  rng=np.random.default_rng(SEED);delta=[];days=part.date.unique()
  for _ in range(1000):
   idx=np.concatenate([np.flatnonzero(part.date.to_numpy()==day) for day in rng.choice(days,len(days),replace=True)]);delta.append(np.mean((raw[idx]>=.5)==y[idx])-np.mean((ps['frozen'][idx]>=.5)==y[idx]))
  uncertainty.append(dict(sport=sport,contrast='validation-selected raw candidate minus frozen on full diagnostic',date_block_bootstrap_resamples=1000,seed=SEED,accuracy_delta_ci95=np.quantile(delta,[.025,.975]).tolist()))
  for name,p in ps.items():
   for gid,day,yy,pp in zip(part.game_id,part.date,y,p):predictions.append(dict(sport=sport,model=name,game_id=gid,date=day,y=int(yy),p=float(pp)))
   for lo,hi in [(.5,.6),(.6,.7),(.7,.8),(.8,.9),(.9,1.0001)]:
    conf=np.maximum(p,1-p);ix=(conf>=lo)&(conf<hi)
    if ix.any():buckets.append(dict(sport=sport,model=name,lower=lo,n=int(ix.sum()),confidence=float(conf[ix].mean()),accuracy=float(((p[ix]>=.5)==y[ix]).mean())))
  # Missing feature probes are research diagnostics, not approved fallback.
  for family in [('rest',['rest_diff','b2b_diff']),('efficiency',[c for c in cols if 'eff' in c or c in ['off_diff','def_diff']])]:
   altered=part[cols].copy()
   for c in family[1]:
    if c in altered:altered[c]=np.nan
   q=model.predict_proba(altered)[:,1];attempts.append(dict(sport=sport,probe=family[0],max_probability_change=float(np.max(abs(q-raw))),finite=bool(np.isfinite(q).all()),qualified_fallback=False))
 (OUT/'results.json').write_text(json.dumps(dict(comparisons=comparisons,attempts=attempts,exclusions=exclusions,uncertainty=uncertainty,coverage={sport:dict(accepted=len(frame),excluded=len(exclusions[sport]),source_denominator=len(frame)+len(exclusions[sport]),declared_coverage_gate=.95,gate_pass=len(frame)/(len(frame)+len(exclusions[sport]))>=.95,denominator_includes_pending=True) for sport,frame in datasets.items()},selected_status='research_only_no_untouched_holdout'),indent=2));pd.DataFrame(predictions).to_csv(OUT/'predictions.csv',index=False);pd.DataFrame(buckets).to_csv(OUT/'calibration_buckets.csv',index=False)
 manifest.extend(dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in OUT.iterdir() if p.is_file());(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2));print(json.dumps(comparisons,indent=2))
if __name__=='__main__':run()
