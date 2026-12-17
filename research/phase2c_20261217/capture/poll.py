"""One manual observation poll. No loop, scheduler or prediction activation."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlsplit
import argparse,json,hashlib
from research.phase2b_20261216.core.acquisition import Fetcher
from .collectors import SPORT_PATHS,espn_events,nhl_events,espn_roster,nhl_roster,persist

def poll_once(sport,kind,*,root,team_id=None):
    sport=sport.upper();date=datetime.now(timezone.utc).strftime('%Y%m%d')
    if kind not in ['events','roster']:raise ValueError('unsupported source kind; announcements need reviewed structured intake')
    if kind=='roster' and not team_id:raise ValueError('explicit team provider ID/abbreviation required')
    if sport=='NHL':
        if team_id and (not team_id.isalpha() or len(team_id)!=3):raise ValueError('NHL team abbreviation required')
        url='https://api-web.nhle.com/v1/'+('schedule/now' if kind=='events' else f'roster/{team_id.upper()}/current')
        adapter=nhl_events if kind=='events' else lambda p:nhl_roster(p,team_id.upper())
    else:
        if sport not in SPORT_PATHS:raise ValueError('unsupported sport')
        if team_id and not str(team_id).isdigit():raise ValueError('exact numeric ESPN provider team ID required')
        path=SPORT_PATHS[sport];url=f'https://site.api.espn.com/apis/site/v2/sports/{path}/'+(f'scoreboard?dates={date}&limit=15'+('&groups=50' if sport=='CBB' else '') if kind=='events' else f'teams/{team_id}/roster')
        adapter=(lambda p:espn_events(sport,p)) if kind=='events' else lambda p:espn_roster(sport,team_id,p)
    root=Path(root);source=f'phase2c:{sport}:{kind}'
    receipt=Fetcher(root/'http').fetch(url,source,access_allowed=True,min_interval=1,max_bytes=1500000,timeout=15,refresh=True,allowed_redirect_hosts=('api-web.nhle.com',) if sport=='NHL' else ())
    raw=Path(receipt['path']).read_bytes();records=adapter(json.loads(raw));result=persist(raw,records,root=root/'store',source_id=source,source_url=url)
    return {'source':source,'acquisition':receipt,'records':len(records),'capture':result,'scheduled':False,'semantics':'provider-directory identity only; no target game roster or availability inferred'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--sport',required=True,choices=['NHL','NBA','NFL','CFB','CBB']);p.add_argument('--kind',required=True,choices=['events','roster']);p.add_argument('--team-id');p.add_argument('--root',required=True,type=Path);p.add_argument('--manual',required=True,action='store_true',help='acknowledge this is one manually requested source poll')
    a=p.parse_args();print(json.dumps(poll_once(a.sport,a.kind,root=a.root,team_id=a.team_id),indent=2))
if __name__=='__main__':main()
