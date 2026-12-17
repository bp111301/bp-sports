"""Explicit knowledge clocks and conservative as-of eligibility."""
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone
from typing import Any
import hashlib,json,math

CLASSES={'verified_point_in_time','conservatively_reconstructed','research_retrospective','unverified','invalid_quarantined'}

def utc(value):
    if value is None:return None
    x=value if isinstance(value,datetime) else datetime.fromisoformat(str(value).replace('Z','+00:00'))
    if x.tzinfo is None or x.utcoffset() is None:raise ValueError('timezone-aware timestamp required')
    return x.astimezone(timezone.utc)

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)

@dataclass(frozen=True)
class Observation:
    source_id: str
    source_url: str
    canonical_entity_id: str | None
    provider_entity_id: str | None
    feature_id: str
    feature_value: Any
    event_time: str | None
    effective_time: str | None
    publication_time: str | None
    first_observed_time: str
    acquisition_time: str
    revision_time: str | None
    source_version: str
    data_quality_status: str
    identity_validation_status: str
    missingness_reason: str | None
    raw_payload_hash: str
    transformation_version: str
    evidence_class: str
    event_id: str | None = None
    publication_evidence: str | None = None
    reconstruction_basis: str | None = None
    data_kind: str = 'past_result'
    sport: str | None = None

    def validate(self):
        for name in ['source_id','source_url','feature_id','source_version','transformation_version']:
            if not getattr(self,name):raise ValueError('missing '+name)
        if self.evidence_class not in CLASSES:raise ValueError('unknown evidence class')
        if self.data_kind not in ['past_result','schedule','announcement','forecast','retrospective_estimate']:raise ValueError('unknown data kind')
        if self.data_quality_status not in ['valid','limited','missing','stale','invalid']:raise ValueError('unknown quality')
        if self.identity_validation_status not in ['verified','unverified','ambiguous','quarantined']:raise ValueError('unknown identity status')
        if self.identity_validation_status=='verified' and (not self.canonical_entity_id or not self.provider_entity_id):raise ValueError('verified identity needs canonical/raw IDs')
        if self.feature_value is None and not self.missingness_reason:raise ValueError('missing value needs explicit reason')
        if self.feature_value is None and self.data_quality_status not in ['missing','limited','invalid']:raise ValueError('null cannot be a valid observed feature')
        canonical(asdict(self))
        if len(self.raw_payload_hash)!=64 or any(x not in '0123456789abcdef' for x in self.raw_payload_hash):raise ValueError('payload SHA256 required')
        clocks={key:utc(getattr(self,key)) for key in ['event_time','effective_time','publication_time','first_observed_time','acquisition_time','revision_time']}
        if clocks['first_observed_time'] is None or clocks['acquisition_time'] is None:raise ValueError('observed/acquisition clocks required')
        if clocks['revision_time'] and clocks['revision_time']>clocks['acquisition_time']:raise ValueError('future revision claim')
        if clocks['publication_time'] and clocks['publication_time']>clocks['acquisition_time']:raise ValueError('future publication claim')
        if self.evidence_class=='verified_point_in_time' and self.publication_time and not self.publication_evidence:raise ValueError('publication clock requires evidence')
        if self.evidence_class=='conservatively_reconstructed' and not self.reconstruction_basis:raise ValueError('reconstruction must state assumptions')
        return self

    def to_dict(self):self.validate();return asdict(self)

def eligibility(obs,cutoff,*,effective_at=None,purpose='formal',allow_reconstructed=False,embargo=timedelta(days=1)):
    try:obs.validate();cut=utc(cutoff);valid=utc(effective_at) if effective_at is not None else cut
    except (ValueError,TypeError) as e:return False,str(e)
    if cut is None:return False,'cutoff missing'
    if obs.identity_validation_status!='verified':return False,'identity review'
    if obs.data_quality_status not in ['valid','limited'] or obs.feature_value is None:return False,'missing or invalid feature'
    effective=utc(obs.effective_time)
    if effective and effective>valid:return False,'future effective state'
    if obs.evidence_class in ['invalid_quarantined','unverified']:return False,'untrusted data class'
    if obs.data_kind=='past_result' and not obs.event_time:return False,'missing precise event clock'
    if obs.data_kind=='past_result' and utc(obs.event_time)>=cut:return False,'target/future result excluded'
    if purpose!='descriptive' and obs.revision_time and utc(obs.revision_time)>cut:return False,'revision after cutoff'
    if purpose!='descriptive' and obs.publication_time and utc(obs.publication_time)>cut:return False,'publication after cutoff'
    if obs.evidence_class=='verified_point_in_time':
        clocks=[utc(obs.first_observed_time),utc(obs.acquisition_time),utc(obs.publication_time),utc(obs.revision_time)]
        if any(x and x>cut for x in clocks):return False,'not known at cutoff'
        return True,'observed pre-cutoff receipt; publication may remain unknown'
    if purpose=='descriptive':return True,'retrospective descriptive only; not a PIT training assertion'
    if obs.evidence_class=='conservatively_reconstructed' and allow_reconstructed and purpose=='development':
        if embargo<timedelta(days=1):return False,'minimum reconstruction embargo is24hours'
        if obs.data_kind!='past_result' or not obs.event_time:return False,'only earlier completed facts can be reconstructed'
        if utc(obs.event_time)+embargo>cut:return False,'reconstruction embargo'
        return True,'conditional reconstruction; historical arrival/publication unverified'
    return False,'retrospective/reconstructed excluded from formal PIT'

def as_of_join(requests,observations,**policy):
    """One value per request: both knowledge time and effective time are respected."""
    out=[]
    for request in requests:
        pool=[];reasons=[]
        for obs in observations:
            if obs.canonical_entity_id!=request['canonical_entity_id'] or obs.feature_id!=request['feature_id']:continue
            if request.get('source_id') and obs.source_id!=request['source_id']:continue
            if request.get('event_id') is not None and obs.event_id!=request['event_id']:continue
            ok,reason=eligibility(obs,request['cutoff'],effective_at=request.get('effective_at'),**policy)
            if ok:pool.append(obs)
            else:reasons.append(reason)
        if pool:
            # Avoid choosing arbitrarily between independent providers by default.
            sources={o.source_id for o in pool}
            if len(sources)>1 and not request.get('source_id'):
                out.append(dict(request,feature_value=None,quality='ambiguous_source',reason='select a declared source priority'));continue
            rank=lambda o:(utc(o.effective_time) or utc(o.event_time) or datetime.min.replace(tzinfo=timezone.utc),utc(o.first_observed_time))
            selected=max(pool,key=rank)
            if len({canonical(o.feature_value) for o in pool if rank(o)==rank(selected)})>1:
                out.append(dict(request,feature_value=None,quality='conflicting_history',reason='same-clock observations disagree'));continue
            out.append(dict(request,feature_value=selected.feature_value,quality=selected.data_quality_status,evidence_class=selected.evidence_class,raw_payload_hash=selected.raw_payload_hash,source_id=selected.source_id))
        else:out.append(dict(request,feature_value=None,quality='missing',reason=sorted(set(reasons)) or ['no observation']))
    return out
