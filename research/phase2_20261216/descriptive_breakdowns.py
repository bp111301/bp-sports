"""Post-selection descriptive stability/coverage, never used to retune a candidate."""
from pathlib import Path
import json,subprocess,importlib.util
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'reports/bp_sports_2_0_phase2/evidence/breakdowns_v1'
def metric(y,p):
 y=np.asarray(y);p=np.clip(np.asarray(p),1e-12,1-1e-12)
 return {'n':len(y),'accuracy':float(((p>=.5)==y).mean()),'brier':float(((p-y)**2).mean()),'log_loss':float((-y*np.log(p)-(1-y)*np.log1p(-p)).mean())}
def run():
 OUT.mkdir(exist_ok=False);stability=[]
 f=pd.read_csv(ROOT/'research/phase2_20261216/football/runs/football-v3-20261216/predictions.csv',dtype={'game_id':str});f['season']=f.block.astype(str).str[:4]
 for (sport,model,season),g in f.groupby(['sport','candidate','season']):stability.append({'sport':sport,'model':model,'season':season,'classification':'reused diagnostic','**':None,**metric(g.home_win,g.p_home)})
 for filename in ['validation_predictions.csv.gz','reused_diagnostic_predictions.csv.gz']:
  g=pd.read_csv(ROOT/'research/phase2_20261216/nhl/results/v3'/filename)
  if 'candidate' not in g:g['candidate']='selected_platt';g['season']='20252026'
  for (model,season),part in g.groupby(['candidate','season']):stability.append({'sport':'NHL','model':model,'season':str(season),'classification':filename,'**':None,**metric(part.home_win,part.probability)})
 pd.DataFrame(stability).drop(columns=['**']).to_csv(OUT/'season_stability.csv',index=False)
 refs=json.loads((ROOT/'reports/bp_sports_2_0_phase2/evidence/pinned_refs.json').read_text());pairs=json.loads(subprocess.check_output(['git','show',refs['cbb-v2-challenger']+':data/cbb/shadow/paired_ledger.json'],cwd=ROOT))
 spec=importlib.util.spec_from_file_location('bball_phase2',ROOT/'research/phase2_20261216/basketball/run.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 rows=[];excluded=[]
 for pair in pairs:
  c=pair['control'];q=pair['challenger'];gid=c['game_id']
  if gid in ['401920567','401929280']:excluded.append({'game_id':gid,'reason':'identity_review'});continue
  if c.get('actual_home_win') not in [0,1]:excluded.append({'game_id':gid,'reason':'pending_or_no_outcome'});continue
  try:m.validate_pair(pair)
  except ValueError as e:excluded.append({'game_id':gid,'reason':str(e)});continue
  neutral=c.get('neutral_site');neutral=str(neutral).lower() if neutral is not None else 'unknown'
  rows.append({'game_id':gid,'date':c['start_time_utc'][:10],'y':c['actual_home_win'],'control':c['home_win_prob'],'challenger':q['home_win_prob'],'neutral':neutral,'season_phase':'Nov early' if c['start_time_utc'][5:7]=='11' else 'Dec later','strength':'closely_matched' if max(c['home_win_prob'],1-c['home_win_prob'])<.6 else 'large_mismatch' if max(c['home_win_prob'],1-c['home_win_prob'])>=.8 else 'middle','roster':str(pair.get('roster_context',{}).get('coverage','unknown'))})
 d=pd.DataFrame(rows);summary=[]
 for field in ['neutral','season_phase','strength']:
  for value,g in d.groupby(field):
   for name in ['control','challenger']:
    summary.append({'stratum':field,'value':value,'model':name,'always_home_accuracy':float(g.y.mean()),**metric(g.y,g[name])})
 summary.extend({'stratum':'all paired accepted','value':'all','model':name,'always_home_accuracy':float(d.y.mean()),**metric(d.y,d[name])} for name in ['control','challenger'])
 rng=np.random.default_rng(20261216);days=d.date.unique();idxs=[np.flatnonzero(d.date.to_numpy()==day) for day in days];delta=[]
 for _ in range(1000):
  ix=np.concatenate([idxs[i] for i in rng.integers(0,len(days),len(days))]);y=d.y.to_numpy()[ix];a=d.control.to_numpy()[ix];b=d.challenger.to_numpy()[ix];delta.append([np.mean(((b>=.5)==y).astype(float)-((a>=.5)==y).astype(float)),np.mean((b-y)**2-(a-y)**2)])
 pd.DataFrame(summary).to_csv(OUT/'cbb_existing_challenger_strata.csv',index=False)
 (OUT/'cbb_existing_paired.json').write_text(json.dumps({'source_n':len(pairs),'accepted_n':len(d),'exclusions':excluded,'summary':summary,'accuracy_brier_delta_ci95':np.quantile(np.array(delta),[.025,.975],axis=0).tolist(),'classification':'post-selection descriptive existing-model prospective cohort; no new model or tuning','conference_nonconference':'not independently classified; no trustworthy conference-vintage join','lower_coverage_teams':'not independently classified; absence of source completeness is not a known roster rating'},indent=2)+'\n')
 print(json.dumps(summary[-2:]))
if __name__=='__main__':run()
