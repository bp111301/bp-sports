"""Bounded public research acquisition. Immutable raw bytes outside Git."""
from pathlib import Path
from datetime import datetime,timezone
import requests,json,hashlib,time
CACHE=Path('/workspace/bp-phase2b-data/football');EV=Path('reports/bp_sports_2_0_phase2b/evidence/football')
SOURCES={
'nfl_players2024':'https://github.com/nflverse/nflverse-data/releases/download/player_stats/player_stats_2024.csv',
'nfl_snaps2024':'https://github.com/nflverse/nflverse-data/releases/download/snap_counts/snap_counts_2024.csv',
'nfl_schedule':'https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv',
'cfb_matchups2024':'https://github.com/sportsdataverse/sportsdataverse-data/releases/download/cfb_matchup_line/cfb_matchup_line_2024.csv',
'cfb_official_incident':'https://site.api.espn.com/apis/site/v2/sports/football/college-football/summary?event=401869534',
'cfbd_access':'https://api.collegefootballdata.com/teams?year=2024',
'nfl_license':'https://raw.githubusercontent.com/nflverse/nflverse-data/master/LICENSE',
'cfb_license':'https://raw.githubusercontent.com/sportsdataverse/sportsdataverse-data/master/LICENSE',
}
def fetch(key,url):
 receipt=CACHE/(key+'.receipt.json')
 if receipt.exists():return json.loads(receipt.read_text())
 now=datetime.now(timezone.utc).isoformat();part=CACHE/(key+'.part');result={'source_id':key,'url':url,'acquired_at':now,'first_observed_at':now,'published_at':None,'historical_class':'research-only retrospective','status':None}
 try:
  with requests.get(url,stream=True,timeout=(10,40)) as response:
   result.update(http_status=response.status_code,etag=response.headers.get('ETag'),last_modified_header=response.headers.get('Last-Modified'))
   response.raise_for_status();n=0
   with part.open('wb') as target:
    for chunk in response.iter_content(262144):
     n+=len(chunk)
     if n>35_000_000:raise ValueError('bounded acquisition limit reached')
     target.write(chunk)
   raw=part.read_bytes();digest=hashlib.sha256(raw).hexdigest();suffix='.json' if key in ('cfb_official_incident','cfbd_access') else '.csv' if 'license' not in key else '.txt';path=CACHE/(digest+suffix)
   if not path.exists():part.replace(path)
   else:part.unlink()
   result.update(status='acquired',bytes=len(raw),sha256=digest,local_path=str(path))
 except Exception as exc:result.update(status='unavailable',reason=str(exc));part.unlink(missing_ok=True)
 receipt.write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 CACHE.mkdir(parents=True,exist_ok=True);EV.mkdir(parents=True,exist_ok=True);receipts=[]
 for k,u in SOURCES.items():receipts.append(fetch(k,u));time.sleep(1)
 (EV/'source_access.json').write_text(json.dumps(receipts,indent=2)+'\n');print(json.dumps([{k:r.get(k) for k in ['source_id','status','http_status','bytes']} for r in receipts]))
