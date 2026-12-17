import json,sqlite3,hashlib
from datetime import datetime,timezone,timedelta
import pytest
from research.phase2c_20261217.capture.collectors import espn_events,nhl_events,espn_roster,structured_announcement,persist,replay
from research.phase2b_20261216.core.contracts import Observation,eligibility

def event():
 return {'events':[{'id':'10','date':'2030-01-02T22:00:00Z','status':{'type':{'name':'STATUS_SCHEDULED','state':'pre','completed':False}},'competitions':[{'id':'10','neutralSite':True,'venue':{'id':'99'},'competitors':[{'homeAway':'home','team':{'id':'1'}},{'homeAway':'away','team':{'id':'2'}}]}]}]}

def test_event_orientation_and_unknown_venue():
 r=espn_events('CBB',event())[0]
 assert r['feature_value']['verified_venue_classification']=='unknown'
 assert r['feature_value']['provider_neutral_site'] is True
 assert r['publication_time'] is None
 assert r['provider_entity_id']=='10'
 assert r['canonical_entity_id']=='CBB:espn:event:10'
 p=event();p['events'][0]['competitions'][0]['competitors'][1]['team']['id']='1'
 with pytest.raises(ValueError):espn_events('CBB',p)
 p=event();p['events'][0]['date']=None
 with pytest.raises(ValueError):espn_events('CBB',p)

def test_duplicate_event_rejected():
 p=event();p['events'].append(p['events'][0])
 with pytest.raises(ValueError):espn_events('NBA',p)

def test_roster_is_directory_not_game_roster():
 r=espn_roster('NFL','1',{'team':{'id':'1'},'athletes':[{'items':[{'id':'7'},{'id':'8'}]}]})[0]
 assert r['event_id'] is None
 assert 'unverified' in r['feature_value']['roster_semantics']
 assert r['data_quality_status']=='limited'
 with pytest.raises(ValueError):espn_roster('NFL','1',{'athletes':[]})
 with pytest.raises(ValueError):espn_roster('NFL','1',{'team':{'id':'2'},'athletes':[{'id':'7'}]})

def announcement():
 return {'provider_entity_id':'espn:7','canonical_entity_id':'NBA:espn:7','event_id':'10','feature_id':'injury_status','value':'Questionable','identity_evidence':'exact independently reviewed provider ID receipt','announcement_evidence':'permitted structured pregame source receipt','data_semantics':'pregame_announcement','event_time':'2030-01-02T22:00:00Z'}

def test_no_invented_availability_probability():
 r=structured_announcement('NBA',announcement(),observed_at='2030-01-02T20:00:00Z')
 assert r['feature_value']['reported_value']['availability_probability'] is None
 assert r['feature_value']['reported_value']['normalized_status']=='Questionable'
 assert r['identity_validation_status']=='unverified'
 assert r['evidence_class']=='unverified'
 assert r['feature_value']['identity_evidence_reference']
 assert r['feature_value']['announcement_evidence_reference']

def test_postgame_starter_does_not_become_announcement():
 r=announcement();r['data_semantics']='postgame_actual_starter'
 with pytest.raises(ValueError):structured_announcement('NHL',r,observed_at='2030-01-02T20:00:00Z')
 r=announcement()
 with pytest.raises(ValueError):structured_announcement('NBA',r,observed_at='2030-01-02T23:00:00Z')

def test_publication_needs_evidence_and_cannot_be_future():
 r=announcement();r['publication_time']='2030-01-02T19:00:00Z'
 with pytest.raises(ValueError):structured_announcement('NBA',r,observed_at='2030-01-02T20:00:00Z')
 r['publication_evidence']='source clock receipt';r['publication_time']='2030-01-02T21:00:00Z'
 with pytest.raises(ValueError):structured_announcement('NBA',r,observed_at='2030-01-02T20:00:00Z')

def test_capture_dedup_revision_chain_and_replay(tmp_path):
 raw=json.dumps(event()).encode();records=espn_events('NBA',event())
 a=persist(raw,records,root=tmp_path,source_id='fixture',source_url='https://example.org/permitted')
 db=tmp_path/'observations.sqlite';before=hashlib.sha256(db.read_bytes()).hexdigest()
 b=persist(raw,records,root=tmp_path,source_id='fixture',source_url='https://example.org/permitted?clock=changed')
 assert a['changed_count']==1 and b['changed_count']==0
 assert hashlib.sha256(db.read_bytes()).hexdigest()==before
 old=replay(tmp_path)[0];records[0]['feature_value']['provider_status']='STATUS_POSTPONED'
 c=persist(b'corrected fixture',records,root=tmp_path,source_id='fixture',source_url='https://example.org/permitted')
 rows=replay(tmp_path)
 assert c['changed_count']==1 and len(rows)==2
 assert rows[1]['previous_observed_value']==old['feature_value']
 assert rows[1]['previous_observation_id']==old['observation_id']
 with sqlite3.connect(db) as con:
  with pytest.raises(sqlite3.IntegrityError):con.execute('DELETE FROM observations')

def test_current_receipt_does_not_validate_historical_cutoff(tmp_path):
 persist(b'fixture',espn_events('NBA',event()),root=tmp_path,source_id='fixture',source_url='https://example.org/permitted')
 r=replay(tmp_path)[0]
 for k in ['previous_observed_value','previous_observation_id','observation_id']:r.pop(k,None)
 assert not eligibility(Observation(**r),'2024-01-01T00:00:00Z')[0]
 assert r['publication_time'] is None
