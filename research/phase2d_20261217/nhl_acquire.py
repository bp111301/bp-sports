"""Bounded new NHL current-source acquisition, versioned receipts, no schedule."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import json
from research.phase2b_20261216.core.acquisition import Fetcher
ROOT=Path(__file__).resolve().parents[2];E=ROOT/'reports/bp_sports_2_0_phase2d/evidence/nhl';DATA=Path('/workspace/bp-phase2d-data/nhl')
def write(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('x') as f:json.dump(obj,f,indent=2,allow_nan=False);f.write('\n')
def pilot():
 f=Fetcher(DATA/'http');receipts=[]
 now=datetime.now(timezone.utc);yesterday=(now-timedelta(days=1)).date().isoformat()
 r=f.fetch('https://api-web.nhle.com/v1/schedule/'+yesterday,'phase2d:NHL:schedule',access_allowed=True,min_interval=1,max_bytes=1500000,timeout=15);receipts.append(r);d=json.loads(Path(r['path']).read_text());games=[g for day in d['gameWeek'] for g in day['games'] if g['gameState'] in ['OFF','FINAL'] and g['gameType']==2]
 if not games:raise ValueError('prior-day sample has no completed games')
 g=max(games,key=lambda g:g['startTimeUTC']);pr=f.fetch(f"https://api-web.nhle.com/v1/gamecenter/{g['id']}/play-by-play",'phase2d:NHL:PBP',access_allowed=True,min_interval=1,max_bytes=2500000,timeout=15);receipts.append(pr);p=json.loads(Path(pr['path']).read_text())
 from research.phase2c_20261217.nhl_research import extract_shots
 shots,exc=extract_shots(p)
 result={'at':now.isoformat(),'schedule':g,'receipts':receipts,'schema_keys':list(p),'game_id':p['id'],'season':p.get('season'),'game_state':p['gameState'],'home':p['homeTeam']['id'],'away':p['awayTeam']['id'],'plays':len(p['plays']),'eligible_shots':len(shots),'exclusions':exc,'example_shot_features':{k:v for k,v in shots[0].items() if k not in ['goal']} if shots else None,'public_source_usage':'bounded research of official public NHL API; ongoing/commercial rights not inferred','raw_payload_in_git':False}
 write(DATA/'private_evidence_raw/pilot_v1.json',result);print(json.dumps({k:v for k,v in result.items() if k not in ['receipts','schedule']},indent=2))
if __name__=='__main__':pilot()
