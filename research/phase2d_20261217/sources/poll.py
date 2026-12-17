"""One manual, bounded source poll; no workflow, loop, model or public forecast writer."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,json,re,subprocess
from research.phase2b_20261216.core.acquisition import Fetcher
from research.phase2d_20261217.observations import ObservationArchive
from research.phase2c_20261217.capture.collectors import espn_events
from .adapters import *

def main():
 p=argparse.ArgumentParser();p.add_argument('--manual',action='store_true',required=True);p.add_argument('--source',choices=['nba-injuries','nfl-practice','cfb-team','cbb-team','cfb-statistics','cbb-statistics','cfb-events','cbb-events','nba-document'],required=True);p.add_argument('--root',type=Path,required=True);p.add_argument('--team-id',default='127');p.add_argument('--document-url');a=p.parse_args();sid=a.source;now=datetime.now(timezone.utc)
 if not str(a.team_id).isdigit():p.error('exact numeric ESPN team ID required')
 if sid=='nba-injuries':url='https://site.api.espn.com/apis/site/v2/sports/basketball/nba/injuries';adapter=lambda b:espn_injuries('NBA',json.loads(b),datetime.now(timezone.utc).isoformat())
 elif sid=='nfl-practice':url='https://www.nfl.com/injuries/';adapter=lambda b:nfl_official_practice(b.decode())
 elif sid=='nba-document':
  url=a.document_url
  if not url or not re.fullmatch(r'https://ak-static\.cms\.nba\.com/referee/injury/[A-Za-z0-9_.-]+\.pdf',url):p.error('explicit official injury-document URL required')
  def adapter(b):
   extracted=subprocess.run(['pdftotext','-layout','-','-'],input=b,capture_output=True,check=True,timeout=10).stdout
   if len(extracted)>2000000:raise ValueError('extracted document exceeds bound')
   return nba_official_document(b,extracted.decode(),url)
 else:
  sport='CFB' if sid.startswith('cfb') else 'CBB';path='football/college-football' if sport=='CFB' else 'basketball/mens-college-basketball';base='https://site.api.espn.com/apis/site/v2/sports/'+path
  if sid.endswith('events'):url=base+'/scoreboard?dates='+now.strftime('%Y%m%d')+'&limit=10'+('&groups=50' if sport=='CBB' else '');adapter=lambda b:espn_events(sport,json.loads(b))
  elif sid.endswith('statistics'):url=base+'/teams/'+a.team_id+'/statistics';adapter=lambda b:college_statistics(sport,json.loads(b),a.team_id)
  else:url=base+'/teams/'+a.team_id;adapter=lambda b:college_team(sport,json.loads(b),a.team_id)
 archive=ObservationArchive(a.root/'store');receipt=Fetcher(a.root/'http').fetch(url,sid,access_allowed=True,max_bytes=2000000,min_interval=1,timeout=15,refresh=True);raw=Path(receipt['path']).read_bytes();result=archive.record_poll(raw,adapter(raw),source_id='phase2d:'+sid,source_url=url,source_schema_version='phase2d-sources-v1');print(json.dumps({'source':sid,'changed_observations':result['changed_count'],'poll_receipt':result['receipt'],'scheduling_enabled':False,'model_eligibility_claimed':False},indent=2))
if __name__=='__main__':main()
