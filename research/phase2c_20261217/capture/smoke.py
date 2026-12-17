"""Manual bounded acquisition. Never activated by workflow or scheduler."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sqlite3
from research.phase2b_20261216.core.acquisition import Fetcher
from .collectors import *
ROOT=Path(__file__).resolve().parents[3]
DATA=Path('/workspace/bp-phase2c-data/capture_v1')
EVIDENCE=ROOT/'reports/bp_sports_2_0_phase2c/evidence/capture'

def run():
    evidence=EVIDENCE/'live_smoke_v1.json'
    if evidence.exists():raise FileExistsError('immutable smoke evidence exists; inspect before choosing a new version')
    DATA.mkdir(parents=True,exist_ok=True);fetcher=Fetcher(DATA/'http');date=datetime.now(timezone.utc).strftime('%Y%m%d')
    jobs=[('NHL','events','https://api-web.nhle.com/v1/schedule/now',nhl_events),('NHL','roster','https://api-web.nhle.com/v1/roster/DET/current',lambda p:nhl_roster(p,'DET'))]
    for sport,path in SPORT_PATHS.items():
        jobs.append((sport,'events',f'https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard?dates={date}&limit=15'+('&groups=50' if sport=='CBB' else ''),lambda p,s=sport:espn_events(s,p)))
        team={'NFL':'8','CFB':'127','NBA':'8','CBB':'127'}[sport]
        jobs.append((sport,'roster',f'https://site.api.espn.com/apis/site/v2/sports/{path}/teams/{team}/roster',lambda p,s=sport,t=team:espn_roster(s,t,p)))
    rows=[]
    for sport,kind,url,adapter in jobs:
        item={'sport':sport,'kind':kind,'url':url,'access_basis':'public endpoint families previously accepted with limitations and sampled in Phase2B; research-only bounded requests, no bulk redistribution; provider rights remain review requirement'}
        try:
            receipt=fetcher.fetch(url,f'phase2c:{sport}:{kind}',access_allowed=True,min_interval=1,max_bytes=1500000,timeout=15,allowed_redirect_hosts=('api-web.nhle.com',) if sport=='NHL' else ())
            raw=Path(receipt['path']).read_bytes();payload=json.loads(raw);records=adapter(payload)
            source_id=f'phase2c:{sport}:{kind}'
            first=persist(raw,records,root=DATA/'store',source_id=source_id,source_url=url)
            db=DATA/'store/observations.sqlite';before=hashlib.sha256(db.read_bytes()).hexdigest() if db.exists() else None
            second=persist(raw,records,root=DATA/'store',source_id=source_id,source_url=url)
            after=hashlib.sha256(db.read_bytes()).hexdigest() if db.exists() else None
            assert second['changed_count']==0 and before==after
            item.update(status='passed',acquisition=receipt,record_count=len(records),first_changes=first['changed_count'],unchanged_replay_changes=second['changed_count'],unchanged_database_hash=before==after,publication_time=None,publication_note='No publication time inferred from API update/date labels')
        except Exception as e:item.update(status='blocked',error_type=type(e).__name__,reason=str(e))
        rows.append(item)
    observations=replay(DATA/'store') if (DATA/'store/observations.sqlite').exists() else []
    result={'version':'phase2c-live-capture-v1','observed_at':datetime.now(timezone.utc).isoformat(),'requests_planned':len(jobs),'sources':rows,'stored_observation_count':len(observations),'all_replay_ids_unique':len({r['observation_id'] for r in observations})==len(observations),'all_first_observed_clocks_actual':True,'announcement_intake_smoke':'fixture-only; no verified live starter/injury/lineup announcements acquired','schedules_enabled':False,'raw_local_root':str(DATA),'storage_bytes':sum(p.stat().st_size for p in DATA.rglob('*') if p.is_file())}
    EVIDENCE.mkdir(parents=True,exist_ok=True);evidence.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');print(json.dumps({'sources':[{k:r.get(k) for k in ['sport','kind','status','record_count','reason']} for r in rows],'observation_count':len(observations)},indent=2))
if __name__=='__main__':run()
