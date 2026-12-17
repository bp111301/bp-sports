"""Manual research capture only. No scheduler, production writer or model call."""
from pathlib import Path
from datetime import datetime,timezone
import json,argparse
from .storage import RawStore,CaptureStore
from .contracts import Observation

def normalize_availability(raw):
    states={x.lower():x for x in ['Available','Probable','Questionable','Doubtful','Out','Unknown']}
    return {'raw_status':raw,'normalized_status':states.get(str(raw).strip().lower(),'Unknown'),'availability_probability':None,'note':'No status-to-probability mapping has been calibrated'}

def capture(payload,records,*,root,source_id,source_url):
    raw=RawStore(root).put(payload);store=CaptureStore(Path(root)/'observations.sqlite');seen=datetime.now(timezone.utc).isoformat();changes=[];staged=[]
    receipt_dir=Path(root)/'receipts';receipt_dir.mkdir(exist_ok=True)
    import hashlib
    receipt_path=receipt_dir/(hashlib.sha256(source_id.encode()).hexdigest()+'-'+raw['sha256']+'.json')
    if not receipt_path.exists():
        with receipt_path.open('x') as f:json.dump(dict(source_id=source_id,source_url=source_url,first_observed_time=seen,acquisition_time=seen,publication_time=None,claimed_record_metadata=[{k:r.get(k) for k in ['provider_entity_id','feature_id','publication_time','publication_evidence','revision_time','source_version']} for r in records],**raw),f,sort_keys=True)
    for record in records:
        if any(k in record for k in ['first_observed_time','acquisition_time','raw_payload_hash']):raise ValueError('manual capture may not backdate observation/acquisition or substitute payload hash')
        body=dict(record,source_id=source_id,source_url=source_url,first_observed_time=seen,acquisition_time=seen,raw_payload_hash=raw['sha256'])
        if not body.get('provider_entity_id'):raise ValueError('raw source entity ID required; keep unstructured report at raw layer')
        staged.append(Observation(**body).validate())
    for obs in staged:
        saved,changed=store.record(obs);changes.append({'observation_id':saved['observation_id'],'changed':changed})
    return {'payload':raw,'observations':changes,'changed_count':sum(x['changed'] for x in changes),'scheduling_enabled':False}

def main():
    p=argparse.ArgumentParser();p.add_argument('--payload',type=Path,required=True);p.add_argument('--records',type=Path,required=True);p.add_argument('--root',type=Path,required=True);p.add_argument('--source-id',required=True);p.add_argument('--source-url',required=True);a=p.parse_args()
    print(json.dumps(capture(a.payload.read_bytes(),json.loads(a.records.read_text()),root=a.root,source_id=a.source_id,source_url=a.source_url),indent=2))
if __name__=='__main__':main()
