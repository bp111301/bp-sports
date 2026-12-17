"""Exact namespace mappings with dated aliases; no fuzzy name inference."""
from dataclasses import dataclass
from .contracts import utc

@dataclass(frozen=True)
class Mapping:
    source_id:str
    provider_id:str
    canonical_id:str
    valid_from:str
    valid_until:str|None
    evidence:str

class IdentityMap:
    def __init__(self,mappings):self.mappings=list(mappings)
    def resolve(self,source_id,provider_id,at):
        when=utc(at);matches=[m for m in self.mappings if m.source_id==source_id and m.provider_id==str(provider_id) and utc(m.valid_from)<=when and (m.valid_until is None or when<utc(m.valid_until)) and m.evidence]
        ids={m.canonical_id for m in matches}
        if len(ids)!=1:raise ValueError('unknown or ambiguous entity identity')
        return ids.pop()

def ordered_match(event_id,home_id,away_id,schedule):
    if not event_id or not home_id or not away_id or home_id==away_id:raise ValueError('invalid identity')
    if str(schedule['event_id'])!=str(event_id) or (str(home_id),str(away_id))!=(str(schedule['home_id']),str(schedule['away_id'])):raise ValueError('schedule opponent/orientation conflict')
    return True
