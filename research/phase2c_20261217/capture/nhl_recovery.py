"""Explicit same-host redirect recovery; retain original safe-stop evidence."""
from .smoke import DATA,EVIDENCE
from .collectors import *
from research.phase2b_20261216.core.acquisition import Fetcher
import hashlib,json

def run():
    out=EVIDENCE/'nhl_recovery_v1.json'
    if out.exists():raise FileExistsError('choose new evidence version')
    fetcher=Fetcher(DATA/'http');rows=[]
    for kind,url,adapter in [('events','https://api-web.nhle.com/v1/schedule/now',nhl_events),('roster','https://api-web.nhle.com/v1/roster/DET/current',lambda p:nhl_roster(p,'DET'))]:
        row={'sport':'NHL','kind':kind,'url':url,'policy':'explicitly approve only same official api-web.nhle.com redirect host; no cross-provider redirect'}
        try:
            r=fetcher.fetch(url,'phase2c:NHL:'+kind,access_allowed=True,min_interval=1,max_bytes=1500000,timeout=15,allowed_redirect_hosts=('api-web.nhle.com',))
            raw=Path(r['path']).read_bytes();records=adapter(json.loads(raw));first=persist(raw,records,root=DATA/'store',source_id='phase2c:NHL:'+kind,source_url=url)
            db=DATA/'store/observations.sqlite';before=hashlib.sha256(db.read_bytes()).hexdigest();second=persist(raw,records,root=DATA/'store',source_id='phase2c:NHL:'+kind,source_url=url)
            assert second['changed_count']==0 and before==hashlib.sha256(db.read_bytes()).hexdigest()
            row.update(status='passed',acquisition=r,record_count=len(records),first_changes=first['changed_count'],second_changes=second['changed_count'],unchanged_db_hash=True)
        except Exception as e:row.update(status='blocked',reason=str(e),error_type=type(e).__name__)
        rows.append(row)
    out.write_text(json.dumps({'observed_at':datetime.now(timezone.utc).isoformat(),'sources':rows,'store_count':len(replay(DATA/'store')),'original_safe_stop_preserved':'live_smoke_v1.json','schedules_enabled':False},indent=2)+'\n');print(json.dumps(rows,indent=2))
if __name__=='__main__':run()
