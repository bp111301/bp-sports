"""Conservative venue evidence and earlier-day feature engineering, research only."""
from datetime import datetime,timezone

def aware(value):
 d=datetime.fromisoformat(str(value).replace('Z','+00:00'))
 if d.tzinfo is None:raise ValueError('Timezone required')
 return d.astimezone(timezone.utc)

def venue_classification(venue_id,home_arena,away_arena,neutral,*,independent_affiliation_verified=False,affiliation_evidence=None):
 if type(neutral) is not bool:return {'classification':'unknown','reason':'neutral state unknown or invalid'}
 evidence=affiliation_evidence or {}
 proof=bool(evidence.get('source_uri') and isinstance(evidence.get('raw_payload_hash'),str) and len(evidence['raw_payload_hash'])==64 and all(c in '0123456789abcdef' for c in evidence['raw_payload_hash'].lower()))
 if not venue_id:return {'classification':'unknown','reason':'missing venue ID'}
 if home_arena==away_arena and home_arena==venue_id:return {'classification':'unknown','reason':'shared venue; geographic advantage unverified'}
 if neutral and venue_id in [home_arena,away_arena]:return {'classification':'unknown','reason':'neutral flag conflicts with reported team arena'}
 if not independent_affiliation_verified or not proof:return {'classification':'unknown','reason':'provider venue IDs only; independent historical affiliation unverified'}
 if venue_id==home_arena and not neutral:return {'classification':'true_home','reason':'verified affiliation'}
 if venue_id==away_arena and not neutral:return {'classification':'true_away','reason':'verified away affiliation'}
 if neutral and home_arena and away_arena:return {'classification':'true_neutral','reason':'independent affiliations and neutral event evidence verified'}
 return {'classification':'unknown','reason':'insufficient venue evidence'}

def normalize_event(event):
 if not event.get('id') or str(event['id']).strip().lower() in ['none','nan']:raise ValueError('Missing event identity')
 if len(event.get('competitions',[]))!=1:raise ValueError('Ambiguous competition identity')
 c=event['competitions'][0]
 if not c.get('id') or str(c['id'])!=str(event['id']):raise ValueError('Event competition identity mismatch')
 if c.get('date') and aware(c['date'])!=aware(event['date']):raise ValueError('Schedule clock conflict requires review')
 people=c['competitors'];home=[p for p in people if p['homeAway']=='home'];away=[p for p in people if p['homeAway']=='away']
 if len(home)!=1 or len(away)!=1:raise ValueError('Ordered identity missing')
 h,a=home[0],away[0]
 for team in [h,a]:
  if not team.get('id') or not team.get('team',{}).get('id'):raise ValueError('Missing team identity')
  if str(team['id'])!=str(team['team']['id']):raise ValueError('Nested team identity disagreement')
 if str(h['id'])==str(a['id']):raise ValueError('Same team identity')
 v=str(c.get('venue',{}).get('id',''));hv=str(h['team'].get('venue',{}).get('id',''));av=str(a['team'].get('venue',{}).get('id',''));cls=venue_classification(v,hv,av,c.get('neutralSite'))
 final=c.get('status',{}).get('type',{}).get('completed',False)
 return {'event_id':str(event['id']),'event_time':aware(event['date']).isoformat(),'season':event.get('season',{}).get('year'),'home_id':str(h['id']),'away_id':str(a['id']),'venue_id':v or None,'home_arena_id':hv or None,'away_arena_id':av or None,'reported_neutral':c.get('neutralSite'),'conference_game':c.get('conferenceCompetition'),'venue_class':cls['classification'],'venue_reason':cls['reason'],'home_points':float(h['score']) if final else None,'away_points':float(a['score']) if final else None,'final':final,'publication_time':None,'eligibility':'research-only retrospective'}

def rolling_features(rows):
 rows=list(rows);seen=set()
 for r in rows:
  if any(not r.get(k) or str(r[k]).strip().lower() in ['','none','nan'] for k in ['event_id','home_id','away_id']):raise ValueError('Missing row identity')
  if str(r['home_id'])==str(r['away_id']):raise ValueError('Same team identity')
  if str(r['event_id']) in seen:raise ValueError('Duplicate event observation requires explicit revision resolution')
  seen.add(str(r['event_id']))
  aware(r['event_time'])
 rows=sorted(rows,key=lambda r:(r['event_time'],str(r['event_id'])));out=[];history={}
 for r in rows:
  cutoff=aware(r['event_time']);row={'event_id':r['event_id'],'cutoff':r['event_time'],'season':r['season']}
  for side in ['home','away']:
   team=r[side+'_id'];past=[x for x in history.get(team,[]) if aware(x['time']).date()<cutoff.date() and x['season']==r['season']]
   row[side+'_prior_games']=len(past);row[side+'_prior_points_mean']=sum(x['points'] for x in past)/len(past) if past else None;row[side+'_observed_gap_days']=(cutoff.date()-aware(past[-1]['time']).date()).days-1 if past else None;row[side+'_rest_days']=None
  out.append(row)
  if r['final']:
   for side in ['home','away']:history.setdefault(r[side+'_id'],[]).append({'time':r['event_time'],'season':r['season'],'points':r[side+'_points']})
 return out

def player_continuity(previous_ids,current_ids):
 if previous_ids is None or current_ids is None:return None
 if not previous_ids:return None
 return len(set(previous_ids)&set(current_ids))/len(set(previous_ids))
