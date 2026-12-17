"""Reconstructed prior-day efficiency from archived team boxes, not provider as-of data."""
from pathlib import Path
import json,math,hashlib,collections
import pandas as pd

def finite_nonnegative(value):
 try:return pd.notna(value) and math.isfinite(float(value)) and float(value)>=0
 except (ValueError,TypeError):return False

def validate_pairs(d):
 if 'team_home_away' not in d:raise ValueError('Missing source orientation')
 for gid,g in d.groupby('game_id',dropna=False):
  if len(g)!=2 or len(set(g.team_id))!=2 or set(g.team_id)!=set(g.opponent_team_id):raise ValueError('Paired opponent identity conflict')
  if set(g.team_home_away)!={'home','away'}:raise ValueError('Paired orientation conflict')
  if pd.to_datetime(g.game_date_time,utc=True).nunique()!=1 or g.season.nunique()!=1:raise ValueError('Paired clock or season conflict')
  a,b=g.iloc[0],g.iloc[1]
  for left,right in [(a.team_score,b.opponent_team_score),(b.team_score,a.opponent_team_score)]:
   if pd.notna(left) and not finite_nonnegative(left):raise ValueError('Invalid paired score')
   if pd.notna(right) and not finite_nonnegative(right):raise ValueError('Invalid paired score')
   if pd.notna(left) and pd.notna(right) and float(left)!=float(right):raise ValueError('Paired score conflict')

def prior_efficiency(frame):
 d=frame.copy();required=['game_id','team_id','opponent_team_id','game_date_time','season','field_goals_attempted','offensive_rebounds','turnovers','free_throws_attempted','team_score','opponent_team_score']
 if any(k not in d for k in required):raise ValueError('Missing source schema')
 if d[['game_id','team_id','opponent_team_id']].isna().any().any():raise ValueError('Missing provider identity')
 if d.duplicated(['game_id','team_id']).any():raise ValueError('Duplicate team observation')
 if (d.team_id==d.opponent_team_id).any():raise ValueError('Same team identity')
 for t in d.game_date_time:
  if pd.Timestamp(t).tzinfo is None:raise ValueError('Naive source clock')
 validate_pairs(d)
 d['utc']=pd.to_datetime(d.game_date_time,utc=True);d=d.sort_values(['utc','game_id','team_id']);out=[];history=collections.defaultdict(list)
 for r in d.to_dict('records'):
  past=[x for x in history[str(r['team_id'])] if x['date']<r['utc'].date() and x['season']==r['season']]
  valid=[x for x in past if x['poss'] is not None and finite_nonnegative(x['score']) and finite_nonnegative(x['against'])];poss=sum(x['poss'] for x in valid)
  out.append({'game_id':str(r['game_id']),'team_id':str(r['team_id']),'opponent_id':str(r['opponent_team_id']),'cutoff':r['utc'].isoformat(),'season':r['season'],'prior_games':len(past),'prior_valid_possession_games':len(valid),'prior_off_eff':100*sum(x['score'] for x in valid)/poss if poss else None,'prior_def_eff':100*sum(x['against'] for x in valid)/poss if poss else None,'publication_time':None,'eligibility':'conservatively reconstructed event chronology; not historically verified arrival'})
  parts=[r[k] for k in ['field_goals_attempted','offensive_rebounds','turnovers','free_throws_attempted']]
  estimate=float(parts[0]-parts[1]+parts[2]+.475*parts[3]) if all(finite_nonnegative(x) for x in parts) else None
  history[str(r['team_id'])].append({'date':r['utc'].date(),'season':r['season'],'poss':estimate if estimate and estimate>0 else None,'score':r['team_score'],'against':r['opponent_team_score']})
 return pd.DataFrame(out)

def run():
 cache=Path('/workspace/bp-phase2b-data/cbb');out=Path(__file__).resolve().parents[3]/'reports/bp_sports_2_0_phase2b/evidence/cbb';receipt=json.loads((cache/'fullseason_receipt.json').read_text());raw=Path(receipt['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==receipt['sha256'];d=pd.read_parquet(receipt['path']);f=prior_efficiency(d);target=cache/'fullseason_v2';target.mkdir(exist_ok=False);d.to_parquet(target/'team_boxes_validated.parquet',index=False);f.to_parquet(target/'prior_efficiency.parquet',index=False)
 pairs=[]  # prior_efficiency already rejects conflicts before any output write
 summary={'games':int(d.game_id.nunique()),'team_game_rows':len(d),'teams':int(d.team_id.nunique()),'season_labels':sorted(map(int,d.season.unique())),'date_min':str(pd.to_datetime(d.game_date_time,utc=True).min()),'date_max':str(pd.to_datetime(d.game_date_time,utc=True).max()),'duplicate_team_game_rows':int(d.duplicated(['game_id','team_id']).sum()),'invalid_pair_game_ids':pairs,'prior_efficiency_usable_rows':int(f.prior_off_eff.notna().sum()),'prior_efficiency_missingness':float(f.prior_off_eff.isna().mean()),'publication_timestamp_complete':0.0,'event_timestamp_complete':1.0,'source_schedule_completeness':'not independently established; lowerdivision opponents can have incomplete histories','new_game_uniqueness_vs_phase2a':'not established; new archived payload acquisition and validated feature family, not claimofallnovel games','possessions_definition':'FGA-OREB+TOV+0.475*FTA; aggregate ratio of priorpoints/priorestimatedpossessions','opponent_adjusted':False,'roster_continuity':'unavailable in team-only archive','eligibility':'B limited reconstructed development research; do not tune prior final diagnostics','receipt':receipt}
 (out/'fullseason_v2_summary.json').write_text(json.dumps(summary,indent=2));manifest=[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in target.glob('*.parquet')];(out/'fullseason_v2_manifest.json').write_text(json.dumps(manifest,indent=2));print(json.dumps({k:v for k,v in summary.items() if k!='receipt'}))
if __name__=='__main__':run()
