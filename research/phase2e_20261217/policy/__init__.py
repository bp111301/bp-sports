"""Reviewed source rights gate, independent of HTTP/robots/storage availability."""
from pathlib import Path
from urllib.parse import urlsplit,unquote,parse_qsl
import json,re
ROOT=Path(__file__).resolve().parents[3]
DEFAULT_REGISTRY=ROOT/'reports/bp_sports_2_0_phase2e/evidence/policy/source_approval_registry_v2.json'
APPROVED={'approved_for_automated_collection','approved_with_restrictions'}
MODES={'automated','bounded_manual'}
class PolicyDenied(ValueError):pass
class SourceApprovalRegistry:
    def __init__(self,path=DEFAULT_REGISTRY):
        self.path=Path(path);self.document=json.loads(self.path.read_text())
        if self.document.get('schema')!='phase2e-source-approval-v1':raise ValueError('unsupported policy registry')
        rows=self.document.get('sources',[])
        if len({r['source_id'] for r in rows})!=len(rows):raise ValueError('duplicate policy source IDs')
        self.sources={r['source_id']:r for r in rows}
        for row in rows:
            if row['status'] in APPROVED:
                if row.get('permission_basis') not in {'explicit_public_data_license','explicit_official_api_permission'}:raise ValueError('HTTP/robots/user authorization is not a source permission grant')
                if not row.get('evidence_ids') or not row.get('automation_permission_verified'):raise ValueError('approved source needs reviewed automation evidence')
                if row.get('max_requests_day',0)<1 or row.get('min_interval_seconds',0)<1:raise ValueError('approved source requires bounded requests')
    def gate(self,config,mode='automated'):
        result={'allowed':False,'status':'unverified','reason':'source not reviewed','max_requests_day':0,'min_interval_seconds':None,'allowed_retained_fields':[],'retain_raw_allowed':False}
        if mode not in MODES:return dict(result,reason='unsupported collection mode')
        if not isinstance(config,dict):return dict(result,reason='collector configuration required')
        row=self.sources.get(config.get('source_id'))
        if row is None:return result
        result.update(status=row['status'],max_requests_day=row.get('max_requests_day',0),min_interval_seconds=row.get('min_interval_seconds'),allowed_retained_fields=row.get('allowed_retained_fields',[]),attribution=row.get('attribution'),policy_evidence_ids=row.get('evidence_ids',[]),retain_raw_allowed=row.get('retain_raw_allowed',False),raw_scope=row.get('raw_scope'),shared_request_budget_key=row.get('shared_request_budget_key'),shared_max_requests_day=row.get('shared_max_requests_day'))
        if row['status'] not in APPROVED:return dict(result,reason=row['blocked_reason'])
        if mode not in row.get('allowed_modes',[]):return dict(result,reason='mode not approved for this source')
        url=config.get('url','')
        try:
            parsed=urlsplit(url);path=unquote(parsed.path)
            if parsed.scheme!='https' or parsed.username or parsed.password or parsed.port not in {None,443}:raise ValueError('HTTPS without credentials/nonstandard ports required')
            if parsed.fragment or any(s in {'.','..'} for s in path.split('/')) or '//' in path:raise ValueError('invalid endpoint path')
            if parsed.hostname not in row['allowed_hosts'] or not any(re.fullmatch(p,path) for p in row['allowed_path_patterns']):raise ValueError('endpoint outside approved source scope')
            if any(k not in row.get('allowed_query_parameters',[]) for k,v in parse_qsl(parsed.query,keep_blank_values=True)):raise ValueError('query parameter outside reviewed scope')
        except (ValueError,TypeError):return dict(result,reason='URL outside approved host/path/query scope')
        fields=config.get('fields')
        if not isinstance(fields,list) or not fields or any(not isinstance(f,str) for f in fields) or not set(fields)<=set(row['allowed_retained_fields']):return dict(result,reason='retained fields outside approved scope')
        if row.get('private_storage_required') and config.get('private_storage') is not True:return dict(result,reason='approved private storage required')
        retention=config.get('retention_days')
        if isinstance(retention,bool) or not isinstance(retention,int) or retention<1:return dict(result,reason='positive declared retention required')
        if row.get('max_retention_days') is not None and retention>row['max_retention_days']:return dict(result,reason='retention exceeds source restriction')
        interval=config.get('interval_seconds',row['min_interval_seconds']);day_cap=config.get('max_requests_day',row['max_requests_day'])
        if isinstance(interval,bool) or not isinstance(interval,(int,float)) or interval<row['min_interval_seconds']:return dict(result,reason='polling exceeds approved frequency')
        if isinstance(day_cap,bool) or not isinstance(day_cap,int) or not 1<=day_cap<=row['max_requests_day']:return dict(result,reason='daily request cap exceeds approval')
        if row.get('shared_request_budget_key'):
            cap=config.get('max_requests_day_global',config.get('shared_max_requests_day'))
            if config.get('max_requests_day_global') is not None and config.get('shared_max_requests_day') is not None and config['max_requests_day_global']!=config['shared_max_requests_day']:return dict(result,reason='conflicting shared daily ceilings')
            if config.get('shared_request_budget_key')!=row['shared_request_budget_key'] or isinstance(cap,bool) or not isinstance(cap,int) or not 1<=cap<=row['shared_max_requests_day']:return dict(result,reason='shared persisted pilot request budget required')
        return dict(result,allowed=True,reason='source rights scope passed; storage/resource/runtime/activation gates remain separate',scope=row['allowed_scope'])
    def require(self,config,mode='automated'):
        result=self.gate(config,mode)
        if not result['allowed']:raise PolicyDenied(result['reason'])
        return result
