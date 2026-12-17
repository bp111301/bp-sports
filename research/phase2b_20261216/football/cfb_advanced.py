"""Source-ordered team QB histories; no future actual starter or player-name join."""
from pathlib import Path
import pandas as pd,numpy as np,json,hashlib
import importlib.util
_spec=importlib.util.spec_from_file_location('_phase2b_football_features',Path(__file__).with_name('features.py'));_features=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_features)
canonical_cfb_id=_features.canonical_cfb_id
neutral_flag=_features.neutral_flag
CACHE=Path('/workspace/bp-phase2b-data/football');EV=Path('reports/bp_sports_2_0_phase2b/evidence/football')
def construct(passing,schedule,targets):
 if schedule.game_id.duplicated().any():raise ValueError('duplicate schedule identity')
 schedule=schedule.copy()
 for value in schedule.start_date:
  if pd.Timestamp(value).tzinfo is None:raise ValueError('aware source schedule timestamp required')
 schedule['clock']=pd.to_datetime(schedule.start_date,utc=True,errors='raise');lookup=schedule.set_index('game_id');accepted=[];rejected=[];tainted=set()
 if passing.duplicated().any():raise ValueError('exact duplicate passing source row')
 ambiguous=set(tuple(x) for x in passing.loc[passing.duplicated(['game_id','pos_team_id','passer_player_name'],keep=False),['game_id','pos_team_id']].itertuples(index=False,name=None)) if 'passer_player_name' in passing else set()
 for r in passing.to_dict('records'):
  try:
   tid=canonical_cfb_id(r['pos_team_id']);g=lookup.loc[r['game_id']]
   if tid not in [canonical_cfb_id(g.home_id),canonical_cfb_id(g.away_id)]:raise ValueError('passing team not in canonical event')
   if int(r['season'])!=int(g.season):raise ValueError('season mismatch')
   if (r['game_id'],r['pos_team_id']) in ambiguous:raise ValueError('ambiguous source player rows; no stable ID')
   if not all(np.isfinite(r[k]) and r[k]>=0 and r[k]==int(r[k]) for k in ['Comp','Att','Sck']) or r['Comp']>r['Att']:raise ValueError('invalid counts')
   accepted.append(dict(r,team_id=tid,clock=g.clock))
  except (ValueError,KeyError) as exc:
   rejected.append({'game_id':str(r.get('game_id')),'reason':str(exc)})
   if r.get('game_id') in lookup.index:
    g=lookup.loc[r['game_id']]
    # Identity ambiguity can affect either side: retain an explicit unknown game.
    for tid2 in [canonical_cfb_id(g.home_id),canonical_cfb_id(g.away_id)]:tainted.add((r['game_id'],tid2))
 valid_count=len(accepted)
 accepted=[r for r in accepted if (r['game_id'],r['team_id']) not in tainted]
 for gid,tid in tainted:
  g=lookup.loc[gid];accepted.append({'game_id':gid,'team_id':tid,'season':g.season,'clock':g.clock,**{k:np.nan for k in ['Comp','Att','Sck','EPA','CPOE']},'invalid_team_game':True})
 d=pd.DataFrame(accepted);out=[]
 for t in targets.itertuples():
  if t.game_id not in lookup.index:continue
  g=lookup.loc[t.game_id]
  if canonical_cfb_id(t.home_team_id)!=canonical_cfb_id(g.home_id) or canonical_cfb_id(t.away_team_id)!=canonical_cfb_id(g.away_id):raise ValueError('target ordered IDs disagree')
  for side in ['home','away']:
   tid=canonical_cfb_id(getattr(t,side+'_team_id'));h=d[(d.team_id==tid)&(d.season==t.season)&(d.clock.dt.floor('D')<g.clock.floor('D'))];recent=h.groupby('game_id').clock.max().sort_values().tail(3).index;a=h[h.game_id.isin(recent)];attempts=a.Att.sum(min_count=len(a)) if len(a) else 0;dropbacks=attempts+a.Sck.sum(min_count=len(a)) if len(a) else 0;weighted=a[a.Att.gt(0)]
   def ratio_sum(col,denom):return float(a[col].sum()/denom) if len(a) and denom>0 and np.isfinite(a[col]).all() else None
   out.append({'game_id':str(t.game_id),'season':int(t.season),'team_id':tid,'event_time':g.clock.isoformat(),'event_date_granularity':'aware_timestamp','source_history_max_time':h.clock.max().isoformat() if len(h) else None,'prior_games':len(recent),'prior3_completion_rate':ratio_sum('Comp',attempts),'prior3_sack_rate':ratio_sum('Sck',dropbacks),'prior3_epa_per_dropback':ratio_sum('EPA',dropbacks),'prior3_cpoe':float((weighted.CPOE*weighted.Att).sum()/attempts) if attempts>0 and np.isfinite(weighted.CPOE).all() else None,'prior_history_quality':'invalid_source_team_game' if any((gid,tid) in tainted for gid in recent) else 'valid_or_initially_missing','future_starter_status':'unknown','publication_time':None,'model_vintage':'EPA/CPOE provider model version and training seasons unverified; retrospective only','readiness':'B counts; EPA/CPOE retrospective development diagnostic only'})
 return pd.DataFrame(out),rejected,valid_count
def run():
 def load(k,compression=None):return pd.read_csv(json.loads((CACHE/(k+'.receipt.json')).read_text())['local_path'],compression=compression)
 out=CACHE/'cfb_advanced_v2';out.mkdir(exist_ok=False);passing=load('cfb_passing2024');schedule=load('cfb_schedule_aware2024','gzip');targets=load('cfb_matchups2024');d,rejected,accepted=construct(passing,schedule,targets);file=out/'team_qb_prior3.parquet';d.to_parquet(file,index=False)
 manifest={'path':str(file),'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'bytes':file.stat().st_size,'raw_passer_rows':len(passing),'accepted_passer_rows':accepted,'raw_schedule_rows':len(schedule),'target_games':len(targets),'feature_games':d.game_id.nunique(),'feature_rows':len(d),'team_count':d.team_id.nunique(),'seasons':[2024],'aware_event_time_fraction':float(d.event_time.notna().mean()),'publication_timestamp_fraction':0.0,'counts_nonmissing':float(d.prior3_completion_rate.notna().mean()),'epa_nonmissing':float(d.prior3_epa_per_dropback.notna().mean()),'cpoe_nonmissing':float(d.prior3_cpoe.notna().mean()),'stable_player_id_available':False,'rejected_rows':rejected,'limitations':['2024overlaps earlierresearch; notnewindependentholdout','No advancedmetric historical modeltrainingvintage','Aware retrospective schedules are not historical publication receipts','Teamaggregate only, no individualplayername matching or targetstarterlabel'],'code_version':'cfb_advanced.py v2','newdownload_bytes':934550}
 (EV/'cfb_advanced_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps({k:v for k,v in manifest.items() if k!='rejected_rows'}))
if __name__=='__main__':run()
