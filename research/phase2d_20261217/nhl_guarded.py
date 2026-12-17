"""Bind frozen-provider-compatible input dictionaries to exact acquired raw bytes.

This adds a validation boundary; no weights or feature arithmetic change. Existing
operational smoke is replayed for audit, never recreated/backdated as a forecast.
"""
import json
from pathlib import Path
from urllib.parse import urlsplit
from . import nhl_compatible as model

VERSION='nhl-phase2d-source-guard-v1'
def validate_event_context_schema(payload):
    seen=set()
    for e in payload.get('plays',[]):
        order=e.get('sortOrder')
        if type(order) is not int or order in seen:raise model.Blocked('invalid/duplicate event sort order')
        seen.add(order)
        if e.get('periodDescriptor',{}).get('periodType')=='SO':continue
        period=e.get('periodDescriptor',{}).get('number');text=e.get('timeInPeriod')
        try:
            parts=text.split(':');mm,ss=map(int,parts)
            valid=len(parts)==2 and type(period) is int and 1<=period<=4 and 0<=mm<=20 and 0<=ss<60 and (mm<20 or ss==0)
        except (ValueError,TypeError,AttributeError):valid=False
        if not valid:raise model.Blocked('invalid event context clock/period schema')
def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)
def validate_raw_binding(snapshot,pbps,target,receipts,created_at):
    model.check_receipts(receipts,created_at)
    catalogues=[];raw_pbp={}
    for receipt in receipts:
        url=urlsplit(receipt['source_url'])
        if url.scheme!='https' or url.netloc!='api-web.nhle.com':raise model.Blocked('unapproved NHL source host')
        value=json.loads(Path(receipt['path']).read_text())
        if '/v1/schedule/' in url.path:
            if 'gameWeek' not in value:raise model.Blocked('raw schedule schema mismatch')
            catalogues.append(value)
        elif '/v1/gamecenter/' in url.path and url.path.endswith('/play-by-play'):
            gid=value.get('id')
            if url.path!=f'/v1/gamecenter/{gid}/play-by-play':raise model.Blocked('PBP URL/event identity mismatch')
            if gid in raw_pbp and canonical(raw_pbp[gid])!=canonical(value):raise model.Blocked('conflicting acquired PBP revisions')
            validate_event_context_schema(value)
            raw_pbp[gid]=value
    if not catalogues:raise model.Blocked('no raw-bound current season schedule')
    rebuilt=model.snapshot_schedule(catalogues)
    sig=lambda s:{'official_season_start':s['official_season_start'],'calendar_dates':sorted(s['calendar_dates']),'games':sorted(s['games'],key=lambda g:g['id'])}
    if canonical(sig(snapshot))!=canonical(sig(rebuilt)):raise model.Blocked('schedule snapshot not bound to acquired payload')
    targets=[g for payload in catalogues for d in payload['gameWeek'] for g in d['games'] if g.get('id')==target.get('id')]
    if not targets or not any(canonical(target)==canonical(g) for g in targets):raise model.Blocked('target not bound to acquired schedule')
    required=set(sum(model.eligible_history_ids(rebuilt,target).values(),[]))
    for gid in required:
        if gid not in raw_pbp or gid not in pbps:raise model.Blocked('required acquired PBP missing')
        if canonical(raw_pbp[gid])!=canonical(pbps[gid]):raise model.Blocked('PBP inputs not bound to acquired bytes')
    return {'raw_schedule_catalogues':len(catalogues),'raw_bound_required_pbp_games':len(required),'source_payload_binding_passed':True}

def guarded_live_features(snapshot,pbps,target,receipts,created_at,*,pinned=None):
    binding=validate_raw_binding(snapshot,pbps,target,receipts,created_at)
    frame,context=model.live_features(snapshot,pbps,target,receipts,created_at,pinned=pinned)
    context['source_guard_version']=VERSION;context['raw_binding']=binding
    return frame,context
