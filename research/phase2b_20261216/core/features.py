"""Past-only rolling summaries and transparent schedule-fatigue diagnostics."""
from datetime import timedelta
from math import radians,sin,cos,asin,sqrt
from .contracts import utc

def prior_summary(games,entity_id,cutoff,feature,*,target_event_id,window=5,embargo=timedelta(days=1),season=None):
    cut=utc(cutoff)
    if window<1 or embargo<timedelta(0):raise ValueError('invalid window/embargo')
    # Corrections require their observation clock <=cutoff; later versions never backfill.
    visible={}
    for row in games:
        if row['event_id']==target_event_id:continue
        if row['entity_id']!=entity_id or (season is not None and row.get('season')!=season):continue
        if utc(row['completed_at'])+embargo>cut or utc(row['completed_at'])>=cut:continue
        if not row.get('observed_at') or utc(row['observed_at'])>cut:continue
        if row.get('identity_status')!='verified' or row.get('status')!='final':continue
        key=row['event_id'];previous=visible.get(key)
        if previous is None or utc(row['observed_at'])>utc(previous['observed_at']):visible[key]=row
    rows=sorted(visible.values(),key=lambda r:(utc(r['completed_at']),r['event_id']))[-window:]
    values=[r.get(feature) for r in rows];valid=[float(v) for v in values if v is not None]
    import math
    if any(not math.isfinite(v) for v in valid):raise ValueError('nonfinite feature')
    return {'value':sum(valid)/len(valid) if valid else None,'used_games':len(valid),'eligible_games':len(rows),'missing_games':len(rows)-len(valid),'missingness_reason':None if valid else 'no valid prior history','max_source_completed_at':max((r['completed_at'] for r in rows),default=None),'target_excluded':True}

def haversine_km(a,b):
    lat1,lon1=map(radians,a);lat2,lon2=map(radians,b)
    if any(abs(float(x))>90 for x in [a[0],b[0]]) or any(abs(float(x))>180 for x in [a[1],b[1]]):raise ValueError('invalid coordinates')
    return 6371.0088*2*asin(min(1,sqrt(sin((lat2-lat1)/2)**2+cos(lat1)*cos(lat2)*sin((lon2-lon1)/2)**2)))

def schedule_features(schedule,entity_id,event_id,cutoff,*,history_complete=False):
    cut=utc(cutoff);visible={}
    for r in schedule:
        if r['entity_id']!=entity_id or utc(r['observed_at'])>cut:continue
        previous=visible.get(r['event_id'])
        if previous is None or utc(r['observed_at'])>utc(previous['observed_at']):visible[r['event_id']]=r
    target=visible.get(event_id)
    if not target or target.get('status') in ['cancelled','postponed'] or target.get('identity_status')!='verified':return {'quality':'blocked','reason':'target schedule missing/postponed/identity review'}
    start=utc(target['start_time'])
    if cut>=start:return {'quality':'blocked','reason':'cutoff is not pregame'}
    past=sorted([r for k,r in visible.items() if k!=event_id and r.get('status')=='final' and r.get('identity_status')=='verified' and utc(r['start_time'])<min(start,cut)],key=lambda r:utc(r['start_time']))
    if not past:return {'quality':'limited','rest_days':None,'back_to_back':None,'games_in_four_nights':None,'games_in_six_nights':None,'travel_km':None,'timezone_change_hours':None,'reason':'no verified prior schedule history'}
    last=past[-1];delta=(start.date()-utc(last['start_time']).date()).days
    coords=last.get('coordinates'),target.get('coordinates');tz=last.get('utc_offset_hours'),target.get('utc_offset_hours')
    venue_role=target.get('venue_role');streak=0
    for old in reversed(past):
        if old.get('venue_role')!=venue_role:break
        streak+=1
    return {'quality':'limited' if not all(coords) else 'valid','rest_days':max(0,delta-1) if history_complete else None,'observed_gap_days':delta,'back_to_back':delta==1 if history_complete or delta==1 else None,'games_in_four_nights':(1+sum(0<(start.date()-utc(r['start_time']).date()).days<4 for r in past)) if history_complete else None,'games_in_six_nights':(1+sum(0<(start.date()-utc(r['start_time']).date()).days<6 for r in past)) if history_complete else None,'travel_km':haversine_km(*coords) if all(coords) else None,'timezone_change_hours':tz[1]-tz[0] if all(x is not None for x in tz) else None,'venue_streak_including_target':streak+1 if history_complete and venue_role in ['home','away'] else None,'distance_interpretation':'venue-to-venue great-circle proxy, not actual team itinerary','history_complete':history_complete,'day_basis':'UTC calendar dates; local-night validation required','timezone_basis':'source offset at actual dates; no guessed timezone','reason':None if all(coords) else 'verified venue coordinates unavailable'}
