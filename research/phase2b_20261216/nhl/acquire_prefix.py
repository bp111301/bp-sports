"""One bounded official regular-season prefix; no production or model work."""
from pathlib import Path
from datetime import date,timedelta,datetime,timezone
import json,hashlib,time,requests
CACHE=Path('/workspace/bp-phase2b-data/nhl');OUT=CACHE/'prefix_2024_v1';OUT.mkdir(exist_ok=True)
LIMIT=120_000_000
class Restricted(Exception):pass
def run():
 receipts=[]
 total=sum(json.loads(p.read_text())['bytes'] for p in OUT.rglob('*.receipt.json'))
 if (OUT/'acquisition_status.json').exists():total=max(total,json.loads((OUT/'acquisition_status.json').read_text()).get('new_network_bytes',0))
 run_start_bytes=total
 def fetch(route,path):
  nonlocal total
  receipt=path.with_suffix(path.suffix+'.receipt.json');url='https://api-web.nhle.com/v1/'+route
  if path.exists() and receipt.exists():
   raw=path.read_bytes();meta=json.loads(receipt.read_text());assert hashlib.sha256(raw).hexdigest()==meta['payload_sha256'];receipts.append(meta);return json.loads(raw)
  if total>=LIMIT:raise Restricted('Network budget reached')
  r=requests.get(url,timeout=30,stream=True)
  if r.status_code in [403,429]:raise Restricted(f'Access restriction {r.status_code}; stop; Retry-After={r.headers.get("Retry-After")}')
  r.raise_for_status();raw=b''
  for chunk in r.iter_content(65536):
   total+=len(chunk);raw+=chunk
   if total>LIMIT:raise Restricted('Network size budget reached')
  obj=json.loads(raw);path.parent.mkdir(exist_ok=True,parents=True);raw_path=CACHE/'raw'/hashlib.sha256(raw).hexdigest()
  if not raw_path.exists():raw_path.write_bytes(raw)
  now=datetime.now(timezone.utc).isoformat();meta={'source_url':url,'payload_sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'acquired_at':now,'first_observed_time':now,'publication_time':None,'raw_path':str(raw_path),'historical_class':'retrospective','redistribution':'raw stayslocal, rights notverified'};path.write_bytes(raw);receipt.write_text(json.dumps(meta,indent=2));receipts.append(meta);time.sleep(1);return obj
 try:
  targets={};cursor=date(2024,10,4)
  while cursor<=date(2024,12,31):
   d=fetch('schedule/'+cursor.isoformat(),OUT/'schedules'/(cursor.isoformat()+'.json'))
   for day in d.get('gameWeek',[]):
    for g in day.get('games',[]):
     start=datetime.fromisoformat(g['startTimeUTC'].replace('Z','+00:00'))
     if g.get('gameType')==2 and g.get('season')==20242025 and start<datetime(2025,1,1,tzinfo=timezone.utc) and start>=datetime(2024,10,4,tzinfo=timezone.utc):
      if g.get('gameState') not in ['OFF','FINAL']:raise Restricted('Historical catalog contains nonfinal target')
      if g['id'] in targets and any(targets[g['id']][k]!=g[k] for k in ['startTimeUTC','homeTeam','awayTeam']):raise Restricted('Conflicting schedule identity')
      targets[g['id']]=g
   cursor+=timedelta(days=7)
  (OUT/'targets.json').write_text(json.dumps(targets,indent=2));print('TARGETS',len(targets),flush=True)
  for i,(gid,g) in enumerate(sorted(targets.items())):
   old=CACHE/'pbp'/(str(gid)+'.json');path=OUT/'pbp'/(str(gid)+'.json')
   if old.exists():
    meta=json.loads(old.with_suffix('.json.receipt.json').read_text());assert hashlib.sha256(old.read_bytes()).hexdigest()==meta['payload_sha256'];receipts.append(dict(meta,reused_pilot=True));continue
   fetch(f'gamecenter/{gid}/play-by-play',path)
   if i%25==0:print('PROGRESS',i,len(targets),'newbytes',total,flush=True)
  status={'status':'complete','target_games':len(targets),'new_network_bytes':total,'this_run_network_bytes':total-run_start_bytes,'receipt_count':len(receipts),'cutoff':'eventstartUTC2024-10-04 inclusive to2025-01-01 exclusive','no_publication_vintage_proof':True}
 except Exception as e:status={'status':'stopped','reason':str(e),'new_network_bytes':total}
 attempts=OUT/'attempts';attempts.mkdir(exist_ok=True);(attempts/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.json')).write_text(json.dumps(status,indent=2));(OUT/'acquisition_status.json').write_text(json.dumps(status,indent=2));(OUT/'receipts.json').write_text(json.dumps(receipts,indent=2));print(json.dumps(status),flush=True)
if __name__=='__main__':run()
