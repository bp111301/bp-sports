"""Read-only per-source polling freshness, distinct from semantic first-seen age."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
from research.phase2b_20261216.core.contracts import utc

def freshness_snapshot(root,as_of):
    root=Path(root);cut=utc(as_of)
    if cut is None:raise ValueError('aware report cutoff required')
    groups={}
    for p in (root/'poll_receipts').glob('*.json'):
        raw=p.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=p.stem:raise ValueError('poll receipt corrupted')
        r=json.loads(raw)
        if utc(r['acquisition_time'])>cut:continue
        groups.setdefault(r['source_id'],[]).append(r)
    sources=[]
    for source,rows in sorted(groups.items()):
        rows.sort(key=lambda r:(utc(r['acquisition_time']),utc(r['first_observed_time'])))
        latest=rows[-1]
        successful=[r for r in rows if 200<=r['http_status']<300 and r.get('payload') is not None and r.get('normalization_status')=='validated' and not r.get('failure_reason')]
        good=successful[-1] if successful else None
        sources.append({'source_id':source,'source_url':latest['source_url'],'latest_request_at':latest['acquisition_time'],'latest_http_status':latest['http_status'],'latest_failure_reason':latest.get('failure_reason') or latest.get('normalization_error'),'last_successful_validated_poll_at':good['acquisition_time'] if good else None,'seconds_since_successful_poll':(cut-utc(good['acquisition_time'])).total_seconds() if good else None,'latest_success_normalized_rows':good['normalized_record_count'] if good else None,'poll_receipts':len(rows),'slo_threshold_seconds':None,'slo_note':'No continuous freshness SLO asserted; manual bounded samples only. Source-level polling does not prove every individual feature was refreshed.'})
    return {'schema':'phase2d-source-freshness-v1','as_of':cut.isoformat(),'sources':sources,'semantic_first_seen_unchanged':True,'meaning':'Polling receipt age is separate from semantic state age and source publication time. Failed requests do not reset successful freshness.','writes':False}
