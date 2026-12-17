"""Bounded public sample acquisition; payloads stay outside Git."""
from pathlib import Path
import json,hashlib,datetime,time,requests
CACHE=Path('/workspace/bp-phase2b-data/nba');E=Path(__file__).resolve().parents[3]/'reports/bp_sports_2_0_phase2b/evidence/nba'
URLS={
'espn_team_catalog':'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams',
'hoopr_player_2023':'https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_nba_player_boxscores/player_box_2023.parquet',
'hoopr_player_2024':'https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_nba_player_boxscores/player_box_2024.parquet',
'injury_early':'https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-16_12_00AM.pdf',
'injury_late':'https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-16_12_30AM.pdf',
'espn_player_box':'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event=401766128',
'nba_injury_index':'https://official.nba.com/nba-injury-report-2025-26-season/',
'pbpstats':'https://api.pbpstats.com/get-games/nba?Season=2024-25&SeasonType=Regular+Season',
'nba_stats':'https://stats.nba.com/stats/leaguegamelog?Counter=0&DateFrom=&DateTo=&Direction=DESC&LeagueID=00&PlayerOrTeam=P&Season=2024-25&SeasonType=Regular%20Season&Sorter=DATE',
'bbref_robots':'https://www.basketball-reference.com/robots.txt',
'hoopr_player_sample':'https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_nba_player_boxscores/player_box_2025.parquet'}
def main():
 CACHE.mkdir(parents=True,exist_ok=True);out=[]
 for name,url in URLS.items():
  receipt=CACHE/(name+'.receipt.json')
  if receipt.exists():out.append(json.loads(receipt.read_text()));continue
  now=datetime.datetime.now(datetime.timezone.utc).isoformat();r={'source_id':name,'url':url,'acquired_at_utc':now,'publication_at_utc':None,'first_observed_at_utc':now}
  try:
   with requests.get(url,timeout=15,stream=True) as response:
    r['http_status']=response.status_code;r['content_type']=response.headers.get('Content-Type');raw=b''
    if response.status_code==200:
     for part in response.iter_content(65536):
      raw+=part
      if len(raw)>18_000_000:raise ValueError('bounded sample exceeds18MB; stop without retry')
     h=hashlib.sha256(raw).hexdigest();p=CACHE/(h+'.raw');p.write_bytes(raw) if not p.exists() else None;r.update(bytes=len(raw),sha256=h,local_path=str(p),status='acquired')
    else:r['status']='unavailable_no_retry'
  except Exception as ex:r.update(status='unavailable',error=str(ex))
  receipt.write_text(json.dumps(r,indent=2)+'\n');out.append(r);time.sleep(1)
 E.mkdir(parents=True,exist_ok=True);(E/'access_results.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
