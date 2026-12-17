"""Bounded, cached manual acquisition; raw content never placed in Git."""
import requests,time,json,hashlib
from pathlib import Path
CACHE=Path('/workspace/bp-phase2b-data/cbb')
def acquire(url):
 CACHE.mkdir(parents=True,exist_ok=True);key=hashlib.sha256(url.encode()).hexdigest();receipt=CACHE/(key+'.receipt.json')
 if receipt.exists():return json.loads(receipt.read_text())
 response=requests.get(url,timeout=30);response.raise_for_status();raw=response.content
 if len(raw)>20_000_000:raise ValueError('Source exceeds bounded acquisition budget')
 h=hashlib.sha256(raw).hexdigest();path=CACHE/h
 if not path.exists():path.write_bytes(raw)
 row={'url':url,'status':response.status_code,'sha256':h,'bytes':len(raw),'path':str(path),'acquired_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'publication_time':None,'classification':'research-only retrospective','etag':response.headers.get('ETag'),'last_modified':response.headers.get('Last-Modified')};receipt.write_text(json.dumps(row,indent=2));return row
if __name__=='__main__':
 rows=[]
 for dates in ['20241124','20241125','20241126','20241127','20251123','20251124','20251125','20251126']:
  rows.append(acquire('https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&dates='+dates+'&limit=1000'));time.sleep(1)
 (CACHE/'historical_receipts.json').write_text(json.dumps(rows,indent=2));print(json.dumps(rows))
