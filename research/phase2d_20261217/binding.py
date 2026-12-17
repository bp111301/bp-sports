"""Read-only binding of registry references to actual immutable capture evidence.

This authenticates local content/hash/receipt/clock consistency, not provider rights,
remote truth, cross-provider identities or the model's feature semantics.
"""
from pathlib import Path
from dataclasses import fields
from datetime import datetime,timezone
import hashlib,json,sqlite3
from research.phase2b_20261216.core.contracts import Observation,canonical,eligibility,utc

def resolve_observations(root,requests,cutoff,*,approved_root=Path('/workspace/bp-phase2d-data')):
    root=Path(root).resolve();approved_root=Path(approved_root).resolve()
    if approved_root not in root.parents:raise ValueError('isolated approved archive required')
    if not requests:raise ValueError('explicit source requirements required')
    dbpath=root/'observations.sqlite'
    with sqlite3.connect(f'file:{dbpath.as_posix()}?mode=ro',uri=True) as db:
        policy=db.execute("SELECT value FROM store_metadata WHERE key='semantic_policy'").fetchone()
        if not policy or policy[0]!='phase2b-semantic-v2':raise ValueError('unsupported source semantic policy')
        stored={r[0]:json.loads(r[1]) for r in db.execute('SELECT observation_id,body FROM observations')}
    receipts=[]
    for path in (root/'poll_receipts').glob('*.json'):
        raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=path.stem:raise ValueError('poll receipt tampered')
        receipts.append(json.loads(raw))
    refs=[];seen=set();names={f.name for f in fields(Observation)}
    for request in requests:
        oid=request.get('observation_id')
        if oid in seen:raise ValueError('duplicate source requirement')
        seen.add(oid)
        if oid not in stored:raise ValueError('source observation missing')
        row=stored[oid]
        if hashlib.sha256(canonical({k:v for k,v in row.items() if k!='observation_id'}).encode()).hexdigest()!=oid:raise ValueError('source observation content hash mismatch')
        for key in ['source_id','canonical_entity_id','feature_id','event_id']:
            if key not in request or request[key]!=row.get(key):raise ValueError('source contract identity/feature mismatch')
        obs=Observation(**{k:v for k,v in row.items() if k in names})
        ok,reason=eligibility(obs,cutoff,purpose='formal')
        if not ok:raise ValueError('source not eligible: '+reason)
        h=row['raw_payload_hash'];rawpath=root/'raw'/h[:2]/h
        if hashlib.sha256(rawpath.read_bytes()).hexdigest()!=h:raise ValueError('source raw payload corrupted')
        matches=[r for r in receipts if r.get('payload') and r['payload'].get('sha256')==h and r['source_id']==row['source_id'] and r['acquisition_time']==row['acquisition_time'] and r.get('normalization_status')=='validated']
        if not matches:raise ValueError('normalization acquisition receipt missing')
        refs.append({'observation_id':oid,'sha256':h,'source_id':row['source_id'],'canonical_entity_id':row['canonical_entity_id'],'event_id':row['event_id'],'feature_id':row['feature_id'],'first_observed_at':row['first_observed_time'],'acquisition_at':row['acquisition_time'],'publication_at':row['publication_time'],'revision_at':row['revision_time'],'publication_evidence':row['publication_evidence'],'url':row['source_url'],'data_quality_status':row['data_quality_status'],'binding':'verified local capture content/receipt; model semantics and provider rights remain separate gates'})
    return refs

def record_prediction_from_archive(registry,record,requests,archive_root,*,approved_root=Path('/workspace/bp-phase2d-data')):
    if 'source_observations' in record:raise ValueError('source references must come from resolver')
    now=datetime.now(timezone.utc)
    cutoff=min(now,utc(record['cutoff_at']))
    refs=resolve_observations(archive_root,requests,cutoff.isoformat(),approved_root=approved_root)
    return registry.record_prediction(dict(record,source_observations=refs))
