"""Bounded independent xG metadata probe; never download restricted data or models."""
from pathlib import Path
import requests,json,hashlib,time
CACHE=Path('/workspace/bp-phase2b-data/nhl/open_source_probe')
URLS={'package_metadata':'https://api.github.com/repos/danmorse314/hockeyR','package_readme':'https://raw.githubusercontent.com/danmorse314/hockeyR/master/README.md','package_license':'https://raw.githubusercontent.com/danmorse314/hockeyR/master/LICENSE.md','data_metadata':'https://api.github.com/repos/danmorse314/hockeyR-data','data_readme':'https://raw.githubusercontent.com/danmorse314/hockeyR-data/master/README.md','model_metadata':'https://api.github.com/repos/danmorse314/hockeyR-models','model_readme':'https://raw.githubusercontent.com/danmorse314/hockeyR-models/master/README.md'}
def acquire():
 CACHE.mkdir(exist_ok=True,parents=True);out=[]
 for name,url in URLS.items():
  path=CACHE/(name+'.txt')
  # Local completedprobe can be reused by URL receipt instead of re-downloading.
  old=json.loads((CACHE/'receipts.json').read_text()) if (CACHE/'receipts.json').exists() else []
  hit=next((r for r in old if r['url']==url and r['status']==200),None)
  if hit:
   candidates=[p for p in CACHE.glob('*.txt') if hashlib.sha256(p.read_bytes()).hexdigest()==hit['sha256']]
   if candidates:out.append(hit);continue
  r=requests.get(url,timeout=20)
  if r.status_code in [403,429]:raise RuntimeError('Accessrestricted; no retrybypass')
  if len(r.content)>1000000:raise ValueError('Metadata sample exceeds bound')
  path.write_bytes(r.content);out.append(dict(url=url,status=r.status_code,bytes=len(r.content),sha256=hashlib.sha256(r.content).hexdigest()));time.sleep(1)
 return out
if __name__=='__main__':print(json.dumps(acquire(),indent=2))
