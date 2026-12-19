"""Pure normalizer for the sole approved metadata route; never follows asset URLs."""
from datetime import datetime,timezone
from . import DEFAULT_REGISTRY
import json,re

ATTRIBUTION='nflverse-data contributors; https://github.com/nflverse/nflverse-data; CC-BY-4.0; metadata-only, no endorsement'

def normalize_release_metadata(payload,*,observed_at=None):
    if not isinstance(payload,dict) or isinstance(payload.get('id'),bool) or not isinstance(payload.get('id'),int) or payload['id']<=0 or payload.get('tag_name')!='player_stats':raise ValueError('unexpected release identity/schema')
    assets=payload.get('assets')
    if not isinstance(assets,list) or len(assets)>5000:raise ValueError('bounded asset metadata list required')
    if observed_at is None:now=datetime.now(timezone.utc)
    else:
        now=datetime.fromisoformat(observed_at.replace('Z','+00:00'))
        if now.utcoffset() is None:raise ValueError('aware observation cutoff required')
    warnings=[]
    def reported_clock(v,key):
        if v is None:return None
        if not isinstance(v,str):raise ValueError('invalid reported timestamp')
        t=datetime.fromisoformat(v.replace('Z','+00:00'))
        if t.utcoffset() is None:raise ValueError('naive reported timestamp')
        if t>now:warnings.append(key+': provider timestamp after observation; retained as reported metadata, never publication evidence')
        return t.astimezone(timezone.utc).isoformat()
    base={'release_id':payload['id'],'tag_name':'player_stats','published_at':reported_clock(payload.get('published_at'),'release.published_at'),'release_updated_at':reported_clock(payload.get('updated_at'),'release.updated_at'),'asset_count':len(assets),'attribution':ATTRIBUTION}
    records=[];names=set()
    for a in assets:
        if not isinstance(a,dict) or not isinstance(a.get('name'),str) or not a['name'] or len(a['name'])>256 or '/' in a['name'] or '\\' in a['name'] or a['name'] in {'.','..'}:raise ValueError('invalid asset name')
        if a['name'] in names:raise ValueError('duplicate asset metadata name')
        names.add(a['name']);size=a.get('size')
        if isinstance(size,bool) or not isinstance(size,int) or size<0:raise ValueError('invalid asset size')
        digest=a.get('digest')
        if digest is not None and (not isinstance(digest,str) or not re.fullmatch(r'sha256:[0-9a-f]{64}',digest)):raise ValueError('unsupported asset digest')
        value=dict(base,asset_name=a['name'],asset_size=size,asset_updated_at=reported_clock(a.get('updated_at'),'asset.updated_at'),asset_digest=digest)
        records.append({'provider_entity_id':str(payload['id'])+':'+a['name'],'feature_id':'release_asset_metadata','value':value,'identity_status':'verified_within_nflverse_release_metadata','publication_time':None,'missingness_reason':'provider_digest_unavailable' if digest is None else None})
    # Empty release remains a real observation, not a fabricated available asset.
    if not assets:records.append({'provider_entity_id':str(payload['id']),'feature_id':'release_metadata','value':base,'identity_status':'verified_within_nflverse_release_metadata','publication_time':None,'missingness_reason':'no_assets_in_release'})
    return {'records':records,'warnings':warnings,'model_input_eligibility':False,'source_scope':'Release availability metadata only; original release publication is not current asset publication/arrival.'}

REPOSITORY_ATTRIBUTION='nflverse-data contributors; https://github.com/nflverse/nflverse-data; publisher repository metadata; CC-BY-4.0 where applicable; no endorsement'

def normalize_repository_metadata(payload,*,observed_at=None):
    """Publisher repository activity only: never infer release or sports freshness."""
    if not isinstance(payload,dict) or isinstance(payload.get('id'),bool) or not isinstance(payload.get('id'),int) or payload['id']<=0 or payload.get('full_name')!='nflverse/nflverse-data':raise ValueError('unexpected repository identity/schema')
    if payload.get('private') is not False or payload.get('visibility')!='public':raise ValueError('only reviewed public repository metadata is permitted')
    branch=payload.get('default_branch');archived=payload.get('archived')
    if not isinstance(branch,str) or not branch or len(branch)>256 or type(archived) is not bool:raise ValueError('invalid branch/archive metadata')
    now=datetime.now(timezone.utc) if observed_at is None else datetime.fromisoformat(observed_at.replace('Z','+00:00'))
    if now.utcoffset() is None:raise ValueError('aware observation cutoff required')
    warnings=[]
    def reported_clock(key):
        v=payload.get(key)
        if v is None:return None
        if not isinstance(v,str):raise ValueError('invalid reported repository timestamp')
        t=datetime.fromisoformat(v.replace('Z','+00:00'))
        if t.utcoffset() is None:raise ValueError('naive repository timestamp')
        if t>now:warnings.append(key+': after observation; retained only as reported repository metadata, never release/asset publication proof')
        return t.astimezone(timezone.utc).isoformat()
    license=payload.get('license')
    if license is not None and not isinstance(license,dict):raise ValueError('invalid license metadata')
    spdx=(license or {}).get('spdx_id')
    if spdx is not None and not isinstance(spdx,str):raise ValueError('invalid SPDX metadata')
    value={'repo_id':payload['id'],'full_name':'nflverse/nflverse-data','visibility':'public','default_branch':branch,'pushed_at':reported_clock('pushed_at'),'updated_at':reported_clock('updated_at'),'archived':archived,'license_spdx':spdx,'attribution':REPOSITORY_ATTRIBUTION}
    return {'records':[{'provider_entity_id':str(payload['id']),'feature_id':'publisher_repository_metadata','value':value,'identity_status':'verified_within_github_repository_metadata','publication_time':None,'missingness_reason':'repository_license_identifier_unknown' if spdx in {None,'NOASSERTION'} else None}],'warnings':warnings,'model_input_eligibility':False,'source_scope':'Publisher repository availability/activity only; repository push/update does not prove any release asset or sports dataset refreshed.'}
