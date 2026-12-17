"""Permitted bounded official NHL acquisition probe; cache outside Git."""
from pathlib import Path
import json,datetime
from research.phase2b_20261216.core.acquisition import Fetcher
ROOT=Path(__file__).resolve().parents[2]
DATA=Path('/workspace/bp-phase2d-data/nhl');EV=ROOT/'reports/bp_sports_2_0_phase2d/evidence/nhl'
def run():
 out=DATA/'private_evidence_raw/probe_v1.json'
 out.parent.mkdir(parents=True,exist_ok=True)
 if out.exists():raise FileExistsError(out)
 f=Fetcher(DATA/'http');r=f.fetch('https://api-web.nhle.com/v1/schedule/now','phase2d:NHL:schedule',access_allowed=True,min_interval=1,max_bytes=1500000,timeout=15,allowed_redirect_hosts=('api-web.nhle.com',));d=json.loads(Path(r['path']).read_text());complete=[g for day in d.get('gameWeek',[]) for g in day.get('games',[]) if g.get('gameState') in ['OFF','FINAL'] and g.get('gameType')==2];nextg=[g for day in d.get('gameWeek',[]) for g in day.get('games',[]) if g.get('gameState') in ['FUT','PRE'] and g.get('gameType')==2]
 latest=max(complete,key=lambda g:g['startTimeUTC']) if complete else None
 receipts=[r]
 if latest:
  pr=f.fetch(f"https://api-web.nhle.com/v1/gamecenter/{latest['id']}/play-by-play",'phase2d:NHL:PBP',access_allowed=True,min_interval=1,max_bytes=2500000,timeout=15);receipts.append(pr);p=json.loads(Path(pr['path']).read_text());pinfo={'keys':list(p),'id':p['id'],'season':p.get('season'),'gameState':p.get('gameState'),'gameType':p.get('gameType'),'home':p['homeTeam']['id'],'away':p['awayTeam']['id'],'plays':len(p.get('plays',[])),'startTimeUTC':p['startTimeUTC'],'first_play':p.get('plays',[None])[0]}
 else:pinfo=None
 result={'recorded_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_policy':'Official public NHL API families accepted with limitations in Phase2B/2C. Bounded research sampling, 1s interrequest, stop401/403/429; no source rights/redistribution grant inferred. Same-host now redirect only.','schedule_keys':list(d),'schedule_currentDate':d.get('currentDate'),'gameweek_dates':[day['date'] for day in d.get('gameWeek',[])],'complete_count':len(complete),'upcoming_count':len(nextg),'latest_completed':latest,'first_upcoming':min(nextg,key=lambda g:g['startTimeUTC']) if nextg else None,'pbp':pinfo,'receipts':receipts}
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['receipts','latest_completed','first_upcoming','pbp']},indent=2));print(json.dumps(pinfo,indent=2))
if __name__=='__main__':run()
