"""Bounded public source samples; raw payloads stay outside Git."""
from pathlib import Path
from datetime import datetime,timezone
import json,re
from research.phase2b_20261216.core.acquisition import Fetcher
ROOT=Path(__file__).resolve().parents[3];E=ROOT/'reports/bp_sports_2_0_phase2d/evidence/sources';DATA=Path('/workspace/bp-phase2d-data/sources/v1')
JOBS=[('nba_official_index','NBA','https://official.nba.com/nba-injury-report-2025-26-season/'),('nba_provider_injuries','NBA','https://site.api.espn.com/apis/site/v2/sports/basketball/nba/injuries'),('nfl_provider_injuries','NFL','https://site.api.espn.com/apis/site/v2/sports/football/nfl/injuries'),('nfl_official_injuries','NFL','https://www.nfl.com/injuries/'),('cfb_events','CFB','https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?dates=20261217&limit=10'),('cbb_events','CBB','https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?dates=20261217&limit=10&groups=50'),('nws_points','NFL','https://api.weather.gov/points/42.340,-83.046')]
def run():
 out=E/'probe_v1.json'
 if out.exists():raise FileExistsError(out)
 f=Fetcher(DATA/'http');rows=[]
 for sid,sport,url in JOBS:
  item={'source_id':sid,'sport':sport,'url':url,'access_basis':'bounded public route; inherited endpoint family where applicable; no blanket license or commercial permission inferred'}
  try:
   receipt=f.fetch(url,sid,access_allowed=True,max_bytes=2000000,min_interval=1,timeout=15,allowed_redirect_hosts=('www.nfl.com',) if sid=='nfl_official_injuries' else ())
   raw=Path(receipt['path']).read_bytes();item.update(status='acquired',receipt=receipt)
   if sid=='nba_official_index':
    links=sorted(set(re.findall(r'https://ak-static\.cms\.nba\.com/referee/injury/[^"\s<>]+\.pdf',raw.decode(errors='replace'))));item['pdf_links']=links
   elif raw[:1] in [b'{',b'[']:
    p=json.loads(raw);item['top_keys']=list(p)[:20];item['counts']={k:len(v) for k,v in p.items() if isinstance(v,list)}
  except Exception as ex:item.update(status='blocked',error=type(ex).__name__,reason=str(ex))
  rows.append(item)
 with out.open('x') as h:json.dump({'observed_at':datetime.now(timezone.utc).isoformat(),'sources':rows},h,indent=2);h.write('\n')
 print(json.dumps([{k:r.get(k) for k in ['source_id','status','reason','top_keys','counts']} for r in rows],indent=2))
if __name__=='__main__':run()
