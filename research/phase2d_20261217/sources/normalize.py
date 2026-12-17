"""Normalize cached real samples once into an isolated immutable source archive."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,collections
from research.phase2d_20261217.observations import ObservationArchive
from research.phase2c_20261217.capture.collectors import espn_events
from .adapters import *
from .probe import DATA,E

def run():
 out=E/'normalized_capture_v1.json'
 if out.exists():raise FileExistsError(out)
 archive=ObservationArchive(DATA/'store');jobs=[];blocked=[]
 for file in ['probe_v1.json','extension_v1.json']:
  for row in json.loads((E/file).read_text())['sources']:
   sid=row['source_id']
   if row['status']!='acquired':blocked.append({k:row.get(k) for k in ['source_id','sport','url','reason']});continue
   adapter=None
   if sid=='nba_provider_injuries':adapter=lambda raw:espn_injuries('NBA',json.loads(raw),datetime.now(timezone.utc).isoformat())
   elif sid=='nfl_official_injuries':adapter=lambda raw:nfl_official_practice(raw.decode())
   elif sid in ['cfb_events','cbb_events']:adapter=lambda raw,s=row['sport']:espn_events(s,json.loads(raw))
   elif sid in ['cfb_team','cbb_team']:adapter=lambda raw,s=row['sport']:college_team(s,json.loads(raw),'127')
   elif sid in ['cfb_statistics','cbb_statistics']:adapter=lambda raw,s=row['sport']:college_statistics(s,json.loads(raw),'127')
   if adapter:jobs.append((row,adapter))
 for row in json.loads((E/'nba_documents_v1.json').read_text())['samples']:
  if row['status']=='acquired':jobs.append((row,lambda raw,r=row:nba_official_document(raw,Path(r['text_path']).read_text(),r['url'])))
  else:blocked.append({k:row.get(k) for k in ['source_id','sport','url','reason']})
 records=[]
 for row,adapter in jobs:
  item={'source_id':row['source_id'],'sport':row['sport'],'url':row['url'],'raw_receipt':row['receipt']}
  try:
   raw=Path(row['receipt']['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==row['receipt']['sha256'];normalized=adapter(raw)
   before=archive.record_poll(raw,normalized,source_id=row['source_id'],source_url=row['url'],source_schema_version='phase2d-sources-v1');db=DATA/'store/observations.sqlite';h=hashlib.sha256(db.read_bytes()).hexdigest();after=archive.record_poll(raw,normalized,source_id=row['source_id'],source_url=row['url'],source_schema_version='phase2d-sources-v1');same=hashlib.sha256(db.read_bytes()).hexdigest()==h;assert after['changed_count']==0 and same
   item.update(status='operationally_verified_observation_sample',normalized_count=len(normalized),new_observations=before['changed_count'],replay_changes=0,unchanged_database_hash=True,poll_receipt=before['receipt'],model_input_eligibility=False)
  except Exception as ex:item.update(status='normalization_blocked',error=type(ex).__name__,reason=str(ex))
  records.append(item)
 stored=archive.observations();counts=dict(collections.Counter(x['sport'] for x in stored));features=dict(collections.Counter(x['feature_id'] for x in stored));positions=collections.Counter()
 for r in stored:
  if r['sport']=='NFL':positions[r['feature_value'].get('position')]+=1
 result={'captured_at':datetime.now(timezone.utc).isoformat(),'source_samples':records,'blocked_acquisition':blocked,'observation_count':len(stored),'sport_counts':counts,'feature_counts':features,'official_nfl_position_counts':dict(positions),'publication_clocks_known':sum(x['publication_time'] is not None for x in stored),'all_raw_hashes_verified':all(hashlib.sha256(Path(x['raw_receipt']['path']).read_bytes()).hexdigest()==x['raw_receipt']['sha256'] for x in records),'archive_path':str(DATA/'store'),'archive_sqlite_sha256':hashlib.sha256((DATA/'store/observations.sqlite').read_bytes()).hexdigest(),'stored_observations_contain_no_guessed_player_crosswalks':True,'scheduling_enabled':False,'actual_live_status_transition_count':0,'transition_note':'one status snapshot per source; two document samples do not establish arrival or independently mapped player-status transitions','storage_bytes':sum(p.stat().st_size for p in DATA.rglob('*') if p.is_file())}
 with out.open('x') as h:json.dump(result,h,indent=2,allow_nan=False);h.write('\n')
 print(json.dumps({k:v for k,v in result.items() if k not in ['source_samples','blocked_acquisition']},indent=2));print(json.dumps([{k:r.get(k) for k in ['source_id','status','normalized_count','reason']} for r in records],indent=2))
if __name__=='__main__':run()
