"""Enrich retained historical performance with real event clocks; no starter inference."""
from pathlib import Path
import json,hashlib
import pandas as pd
ROOT=Path(__file__).resolve().parents[3];CACHE=Path('/workspace/bp-phase2b-data/nhl');OUT=CACHE/'goalie_profiles_v3';EVIDENCE=ROOT/'reports/bp_sports_2_0_phase2b/evidence/nhl/goalie_v3'
def run():
 OUT.mkdir(exist_ok=False);EVIDENCE.mkdir(exist_ok=False);d=pd.read_csv(CACHE/'validated_v2/goalie_performance.csv');clocks={};receipts={}
 for p in (CACHE/'pbp').glob('*.json'):
  if p.name.endswith('.receipt.json'):continue
  receipt=json.loads(p.with_suffix('.json.receipt.json').read_text());assert hashlib.sha256(p.read_bytes()).hexdigest()==receipt['payload_sha256'];g=json.loads(p.read_text());clocks[g['id']]=g['startTimeUTC'];receipts[g['id']]=receipt
 d['event_start_utc']=d.game_id.map(clocks);d['first_observed_time']=d.game_id.map(lambda x:receipts[x]['first_observed_time']);d['publication_time']=None;d['source_payload_sha256']=d.game_id.map(lambda x:receipts[x]['payload_sha256']);d['transformation_version']='nhl_goalie_observation_v3';d['selection_eligibility']='past performance only; targetstarter mustcome from independentprecutoff evidence';d.to_csv(OUT/'goalie_observations.csv',index=False)
 p=OUT/'goalie_observations.csv';info={'version':'goalie_v3','observations':len(d),'canonical_goalies':int(d.goalie_id.nunique()),'games':int(d.game_id.nunique()),'aware_event_clock_completeness':float(d.event_start_utc.notna().mean()),'historical_publication_clock_completeness':0,'starter_announcement_receipts_acquired':0,'source_performance_parent':'validated_v2/goalie_performance.csv preserved','event_clock_source':'officialcachedPBP startTimeUTC; fullUTCdayembargo','history_scope':'SEA-opponent slice; observedworkload only, actualrest unknown','readiness':'B conditional reconstructed; C futurestartercapture','no_new_network_requests':True,'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'api_source_sha256':hashlib.sha256(Path(__file__).with_name('goalie_profiles.py').read_bytes()).hexdigest()};(EVIDENCE/'manifest.json').write_text(json.dumps(info,indent=2)+'\n');print(json.dumps(info,indent=2))
if __name__=='__main__':run()
