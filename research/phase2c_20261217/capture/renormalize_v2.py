"""Correct raw provider-ID field from retained raw payloads; no re-downloads."""
from .smoke import DATA,EVIDENCE
from .collectors import *
import json,hashlib
from pathlib import Path

def run():
    target=DATA.parent/'capture_v2';out=EVIDENCE/'normalization_v2.json'
    if target.exists() or out.exists():raise FileExistsError('choose new normalization version')
    first=json.loads((EVIDENCE/'live_smoke_v1.json').read_text())['sources'];recovery=json.loads((EVIDENCE/'nhl_recovery_v1.json').read_text())['sources'];sources=[r for r in first if r['status']=='passed']+recovery;results=[]
    for r in sources:
        if r['status']!='passed':continue
        raw=Path(r['acquisition']['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==r['acquisition']['sha256'];p=json.loads(raw);sport=r['sport'];kind=r['kind'];team={'NFL':'8','CFB':'127','NBA':'8','CBB':'127','NHL':'DET'}[sport]
        records=(nhl_events(p) if sport=='NHL' else espn_events(sport,p)) if kind=='events' else (nhl_roster(p,team) if sport=='NHL' else espn_roster(sport,team,p))
        source=f'phase2c:{sport}:{kind}';a=persist(raw,records,root=target/'store',source_id=source,source_url=r['url']);db=target/'store/observations.sqlite';before=hashlib.sha256(db.read_bytes()).hexdigest();b=persist(raw,records,root=target/'store',source_id=source,source_url=r['url']);assert b['changed_count']==0 and before==hashlib.sha256(db.read_bytes()).hexdigest()
        results.append({'sport':sport,'kind':kind,'records':len(records),'first_changes':a['changed_count'],'repeat_changes':b['changed_count'],'database_hash_unchanged':True,'raw_path':r['acquisition']['path'],'raw_sha256':r['acquisition']['sha256'],'raw_acquisition_time':r['acquisition']['acquisition_time'],'normalization_first_seen_note':'new v2 normalization retains actual current clock; original raw acquisition receipt retained, never backdated'})
    rows=replay(target/'store');assert len(rows)==78
    out.write_text(json.dumps({'version':'phase2c-capture-v2','reason':'provider_entity_id now keeps exact raw numeric event/team ID rather than namespaced canonical key; prior v1 store/evidence retained unchanged','current_store':str(target/'store'),'observations':len(rows),'sources':results,'store_sha256':hashlib.sha256((target/'store/observations.sqlite').read_bytes()).hexdigest(),'network_requests':0,'schedules_enabled':False},indent=2)+'\n')
if __name__=='__main__':run()
