"""Bounded manual source observation adapters; no prediction or scheduler calls."""
from datetime import datetime, timezone
from pathlib import Path
import json, hashlib
from research.phase2b_20261216.core.capture import capture, normalize_availability
from research.phase2b_20261216.core.contracts import utc
from research.phase2b_20261216.core.storage import CaptureStore

VERSION='phase2c-capture-v2'
SPORT_PATHS={'NFL':'football/nfl','CFB':'football/college-football','NBA':'basketball/nba','CBB':'basketball/mens-college-basketball'}

def record(sport,entity,feature,value,*,event_id=None,event_time=None,kind='schedule',identity='verified',quality='valid',publication_time=None,publication_evidence=None,provider_id=None):
    return dict(canonical_entity_id=f'{sport}:{entity}',provider_entity_id=str(provider_id if provider_id is not None else entity),feature_id=feature,feature_value=value,event_time=event_time,effective_time=None,publication_time=publication_time,revision_time=None,source_version=VERSION,data_quality_status=quality,identity_validation_status=identity,missingness_reason=None,transformation_version=VERSION,evidence_class='verified_point_in_time' if identity=='verified' else 'unverified',event_id=event_id,publication_evidence=publication_evidence,reconstruction_basis=None,data_kind=kind,sport=sport)

def espn_events(sport,payload):
    """Exact provider event/team IDs, no independent venue affiliation inferred."""
    if sport not in SPORT_PATHS:raise ValueError('unsupported ESPN sport')
    out=[];seen=set()
    for event in payload.get('events',[]):
        eid=str(event['id']);date=event.get('date')
        if not date:raise ValueError('missing precise event clock')
        utc(date)
        if eid in seen:raise ValueError('duplicate event identity')
        seen.add(eid)
        for comp in event.get('competitions',[]):
            if str(comp.get('id'))!=eid:raise ValueError('ambiguous competition identity')
            teams=comp.get('competitors',[])
            if len(teams)!=2 or {t.get('homeAway') for t in teams}!={'home','away'}:raise ValueError('team orientation not verified')
            ids=[str(t['team']['id']) for t in teams]
            if len(set(ids))!=2:raise ValueError('duplicate opponent identity')
            state=event.get('status',{}).get('type',{})
            value={'provider_event_id':eid,'start_time':date,'provider_state':state.get('state'),'provider_status':state.get('name'),'provider_completed':state.get('completed'),'teams':[{'provider_team_id':str(t['team']['id']),'side':t['homeAway']} for t in teams],'venue_provider_id':str(comp.get('venue',{}).get('id')) if comp.get('venue',{}).get('id') else None,'provider_neutral_site':comp.get('neutralSite'),'verified_venue_classification':'unknown'}
            out.append(record(sport,'espn:event:'+eid,'event_schedule_state',value,event_id=eid,event_time=date,provider_id=eid))
    return out

def nhl_events(payload):
    out=[];seen=set()
    for day in payload.get('gameWeek',[]):
        for game in day.get('games',[]):
            eid=str(game['id']);start=game.get('startTimeUTC')
            if not start:raise ValueError('missing precise NHL event clock')
            utc(start)
            if eid in seen:raise ValueError('duplicate NHL event')
            seen.add(eid);home=str(game['homeTeam']['id']);away=str(game['awayTeam']['id'])
            if home==away:raise ValueError('duplicate NHL opponent')
            value={'provider_event_id':eid,'start_time':start,'provider_state':game.get('gameState'),'home_team_id':home,'away_team_id':away,'game_type':game.get('gameType')}
            out.append(record('NHL','nhl:event:'+eid,'event_schedule_state',value,event_id=eid,event_time=start,provider_id=eid))
    return out

def espn_roster(sport,team_id,payload):
    """Current directory membership is NOT an announced target-game roster."""
    if sport not in SPORT_PATHS:raise ValueError('unsupported sport')
    athletes=[]
    def visit(items):
        for item in items:
            if 'items' in item:visit(item['items'])
            elif 'id' in item:athletes.append(str(item['id']))
    visit(payload.get('athletes',[]))
    if not athletes:raise ValueError('empty/missing roster is unavailable, not an empty eligible lineup')
    if len(athletes)!=len(set(athletes)):raise ValueError('duplicate roster player')
    team=payload.get('team',{})
    if team.get('id') is not None and str(team['id'])!=str(team_id):raise ValueError('roster team mismatch')
    return [record(sport,'espn:team:'+str(team_id),'provider_roster_observation',{'provider_team_id':str(team_id),'provider_player_ids':sorted(athletes),'roster_semantics':'current provider directory only; target-game availability unverified'},kind='announcement',quality='limited',provider_id=str(team_id))]

def nhl_roster(payload,team_abbrev):
    ids=[]
    for group in ['forwards','defensemen','goalies']:
        ids.extend(str(p['id']) for p in payload.get(group,[]))
    if not ids:raise ValueError('empty/missing NHL roster')
    if len(ids)!=len(set(ids)):raise ValueError('duplicate NHL player')
    return [record('NHL','nhl:team:'+team_abbrev,'provider_roster_observation',{'provider_team_abbreviation':team_abbrev,'provider_player_ids':sorted(ids),'roster_semantics':'current provider directory; no starter announcement or target-game availability'},kind='announcement',quality='limited',provider_id=team_abbrev)]

def structured_announcement(sport,entry,*,observed_at):
    """Receipt intake only: no automatic scraping or inference of player status."""
    required=['provider_entity_id','canonical_entity_id','event_id','feature_id','value','identity_evidence','announcement_evidence','data_semantics']
    if any(not entry.get(k) for k in required):raise ValueError('announcement needs independently verified IDs, game and evidence')
    if entry['data_semantics']!='pregame_announcement':raise ValueError('postgame participants/results cannot establish a pregame announcement')
    observed=utc(observed_at)
    if not entry.get('event_time') or utc(entry['event_time'])<=observed:raise ValueError('announcement must be observed before event starts')
    if entry.get('publication_time'):
        if not entry.get('publication_evidence'):raise ValueError('publication clock needs source evidence')
        if utc(entry['publication_time'])>observed:raise ValueError('future publication claim')
    feature=entry['feature_id'];value=entry['value']
    if feature in ['injury_status','player_availability']:
        value=normalize_availability(value)
    value={'reported_value':value,'identity_evidence_reference':entry['identity_evidence'],'announcement_evidence_reference':entry['announcement_evidence'],'evidence_review_status':'unverified manual claims; schema validation is not independent verification'}
    out=record(sport,entry['provider_entity_id'],feature,value,event_id=str(entry['event_id']),event_time=entry['event_time'],kind='announcement',identity='unverified',quality='limited',publication_time=entry.get('publication_time'),publication_evidence=entry.get('publication_evidence'))
    out['canonical_entity_id']=entry['canonical_entity_id']
    return out

def persist(payload,records,*,root,source_id,source_url):
    if not records:return {'changed_count':0,'observations':[],'empty_source':True,'scheduling_enabled':False}
    return capture(payload,records,root=root,source_id=source_id,source_url=source_url)

def replay(root):
    """Read only immutable stored observations; never refresh their clocks."""
    return CaptureStore(Path(root)/'observations.sqlite').read()
