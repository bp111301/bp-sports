"""Bounded resumable official NHL research acquisition. No production entry point."""
from pathlib import Path
import requests,json,hashlib,time
from datetime import datetime,timezone
CACHE=Path('/workspace/bp-phase2b-data/nhl');BASE='https://api-web.nhle.com/v1/'
def fetch(path,name):
 p=CACHE/name;rpath=p.with_suffix(p.suffix+'.receipt.json')
 if p.exists() and rpath.exists():
  if hashlib.sha256(p.read_bytes()).hexdigest()!=json.loads(rpath.read_text())['payload_sha256']:raise ValueError('Cached payload hash mismatch')
  return json.loads(p.read_text())
 r=requests.get(BASE+path,timeout=25)
 if r.status_code in [403,429]:raise RuntimeError(f'Provider restriction {r.status_code}; stop')
 r.raise_for_status();data=r.json();raw=r.content;digest=hashlib.sha256(raw).hexdigest();blob=CACHE/'raw'/digest;blob.parent.mkdir(exist_ok=True)
 if not blob.exists():blob.write_bytes(raw)
 p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(raw);rpath.write_text(json.dumps({'source_url':BASE+path,'acquired_at':datetime.now(timezone.utc).isoformat(),'publication_time':None,'first_observed_time':datetime.now(timezone.utc).isoformat(),'payload_sha256':digest,'bytes':len(raw),'raw_path':str(blob),'historical_class':'retrospective','redistribution':'not authorized; raw remains outside Git'},indent=2));time.sleep(1);return data
if __name__=='__main__':
 s=fetch('club-schedule-season/SEA/20242025','schedule_verified.json');games=[x for x in s['games'] if x['gameType']==2 and x['gameState'] in ['OFF','FINAL']]
 for i,g in enumerate(games):
  fetch(f"gamecenter/{g['id']}/play-by-play",f"pbp/{g['id']}.json")
  if i%10==0:print(i,len(games),flush=True)
 print('completed',len(games),flush=True)
