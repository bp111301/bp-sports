"""Versioned compact evidence and external features from a bounded complete/partial acquisition."""
from pathlib import Path
import json,hashlib,sys
import pandas as pd
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
from research.phase2b_20261216.nhl.prefix_features import extract,build
CACHE=Path('/workspace/bp-phase2b-data/nhl');P=CACHE/'prefix_2024_v1';OUT=P/'validated_v1';E=ROOT/'reports/bp_sports_2_0_phase2b/evidence/nhl/prefix_2024_v1'
def run():
 OUT.mkdir(exist_ok=False);E.mkdir(exist_ok=False,parents=True);targets=list(json.loads((P/'targets.json').read_text()).values());rows=[];goalies=[];errors=[];receipts=[];quality=[]
 for expected in targets:
  gid=expected['id'];p=P/'pbp'/f'{gid}.json'
  if not p.exists():p=CACHE/'pbp'/f'{gid}.json'
  if not p.exists():errors.append({'game_id':gid,'reason':'payload unavailable'});continue
  try:
   r=json.loads(p.with_suffix('.json.receipt.json').read_text());assert hashlib.sha256(p.read_bytes()).hexdigest()==r['payload_sha256'];a,b,q=extract(json.loads(p.read_text()),expected)
   for v in a+b:v['publication_time']=None;v['first_observed_time']=r['first_observed_time'];v['payload_sha256']=r['payload_sha256']
   rows+=a;goalies+=b;quality.append(dict(game_id=gid,**q));receipts.append(r)
  except Exception as exc:errors.append({'game_id':gid,'reason':str(exc)})
 d=pd.DataFrame(rows);g=pd.DataFrame(goalies);f=build(rows,targets)
 for name,table in [('team_games',d),('features',f),('goalie_observations',g)]:table.to_csv(OUT/(name+'.csv'),index=False)
 info={'version':'NHL_regularseason_UTCprefix2024_v1','target_games':len(targets),'validated_games':int(d.game_id.nunique()),'team_game_rows':len(d),'teams':int(d.team_id.nunique()),'goalie_observations':len(g),'goalies':int(g.goalie_id.nunique()),'season':'2024–25','prefix_start_utc':'2024-10-04T00:00:00+00:00','prefix_end_utc_exclusive':'2025-01-01T00:00:00+00:00','all_prefix_source_games_present':not errors,'complete_prefix_team_rows':int(f.complete_schedule_history.sum()),'no_whole_season_completion_claim':True,'net_new_matchups_vs_phase2a':'not established; enhanced eventfeatures for existinghistoricalgameIDs','missingness':{col:float(f[col].isna().mean()) for col in ['near_net_share_5','shot_distance_5','pp_attempts_5','pk_attempts_5','rest_days']},'duplicate_team_game_rate':float(d.duplicated(['game_id','team_id']).mean()),'historical_publication_clock_completeness':0,'aware_event_clock_completeness':float(d.event_start_utc.notna().mean()),'orientation_missing_attempts':int(d.orientation_missing_attempts.sum()),'unknown_situation_attempts':int(d.unknown_situation_attempts.sum()),'invalid_coordinate_attempts':sum(x['invalid_coordinates'] for x in quality),'invalid_ownership_count':sum(x['invalid_ownership'] for x in quality),'readiness':'B retrospective/reconstructed development only; C futurePITcapture; notA','errors':errors}
 (E/'coverage.json').write_text(json.dumps(info,indent=2)+'\n');(E/'dataset_manifest.json').write_text(json.dumps({'sources':receipts,'catalog_sources':[r for r in json.loads((P/'receipts.json').read_text()) if '/schedule/' in r['source_url']],'targets_sha256':hashlib.sha256((P/'targets.json').read_bytes()).hexdigest(),'outputs':[{'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in OUT.glob('*.csv')],'transformation_sha256':hashlib.sha256(Path(__file__).with_name('prefix_features.py').read_bytes()).hexdigest(),'source_acquisition_status':json.loads((P/'acquisition_status.json').read_text())},indent=2)+'\n')
 d.assign(month=d.date.str[:7]).groupby(['season','month']).size().reset_index(name='team_game_rows').to_csv(E/'coverage_by_month.csv',index=False);d.groupby('team_id').size().reset_index(name='team_game_rows').to_csv(E/'coverage_by_team.csv',index=False);d.groupby('provider_neutral_site',dropna=False).size().reset_index(name='team_game_rows').to_csv(E/'coverage_by_provider_venue_flag.csv',index=False)
 distribution=d[['mean_shot_distance','near_net_share','pp_attempts','pk_attempts']].describe().to_dict();(E/'distributions.json').write_text(json.dumps(distribution,indent=2)+'\n');print(json.dumps(info,indent=2))
if __name__=='__main__':run()
