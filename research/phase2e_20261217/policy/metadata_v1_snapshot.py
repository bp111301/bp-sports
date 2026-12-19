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
