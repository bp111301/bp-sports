from pathlib import Path
import json
import pytest
from research.phase2d_20261217.sources.adapters import espn_injuries,nfl_official_practice,college_team,college_statistics,nba_official_document
from research.phase2d_20261217.observations import ObservationArchive

def injury(status='Questionable'):
 return {'status':'success','timestamp':'2026-12-17T23:00Z','injuries':[{'id':'8','injuries':[{'id':'report1','status':status,'date':'2026-12-17T12:00Z','athlete':{'team':{'id':'8'},'position':{'abbreviation':'G'},'links':[{'href':'https://www.espn.com/nba/player/_/id/123/name'}]}}]}]}

def test_explicit_provider_id_and_unknown_publication():
 r=espn_injuries('NBA',injury(),'2026-12-17T18:00Z')[0]
 assert r['provider_entity_id']=='123' and r['publication_time'] is None
 assert r['feature_value']['source_clock_quality']=='future_provider_timestamp_not_publication'
 assert r['feature_value']['status']['availability_probability'] is None
 assert not r['feature_value']['target_game_availability_verified']

def test_no_name_matching_or_conflicting_identity():
 p=injury();p['injuries'][0]['injuries'][0]['athlete']['links']=[]
 with pytest.raises(ValueError,match='provider athlete'):espn_injuries('NBA',p,'2026-12-17T18:00Z')
 p=injury();p['injuries'][0]['injuries'][0]['athlete']['id']='456'
 with pytest.raises(ValueError,match='conflicting'):espn_injuries('NBA',p,'2026-12-17T18:00Z')

def test_team_conflict_duplicate_and_missing_status():
 p=injury();p['injuries'][0]['injuries'][0]['athlete']['team']['id']='9'
 with pytest.raises(ValueError,match='team conflict'):espn_injuries('NBA',p,'2026-12-17T18:00Z')
 p=injury();p['injuries'][0]['injuries']*=2
 with pytest.raises(ValueError,match='duplicate'):espn_injuries('NBA',p,'2026-12-17T18:00Z')
 r=espn_injuries('NBA',injury(None),'2026-12-17T18:00Z')[0]
 assert r['feature_value']['status']['normalized_status']=='Unknown'

NFL='<div class="d3-o-section-sub-title">Team label</div><table><thead><tr>'+''.join('<th>'+x+'</th>' for x in ['Player','Position','Injuries','Practice Status','Game Status'])+'</tr></thead><tbody><tr><td><a href="/players/official-id/">Name</a></td><td>QB</td><td></td><td>Limited Participation in Practice</td><td></td></tr></tbody></table>'

def test_official_nfl_practice_is_not_game_or_cross_provider_mapping():
 r=nfl_official_practice(NFL)[0];v=r['feature_value']
 assert r['provider_entity_id']=='/players/official-id/'
 assert v['position']=='QB' and v['game_status']['normalized_status']=='Unknown'
 assert v['crosswalk_to_GSIS_or_PFR'] is None and not v['target_game_availability_verified']
 with pytest.raises(ValueError,match='schema|unavailable'):nfl_official_practice(NFL.replace('<th>Practice Status</th>','<th>Renamed</th>'))
 with pytest.raises(ValueError,match='duplicate'):nfl_official_practice(NFL+NFL)

def test_college_current_affiliation_is_not_historical_venue_evidence():
 p={'team':{'id':'127','groups':{'id':'7','isConference':True,'parent':{'id':'50'}}}}
 r=college_team('CBB',p,'127')[0]
 assert not r['feature_value']['verified_historical_affiliation']
 assert r['feature_value']['verified_venue_classification']=='unknown'
 with pytest.raises(ValueError,match='identity'):college_team('CBB',p,'128')

def statistics(values):return {'status':'success','team':{'id':'127'},'season':{'year':2027},'results':{'stats':{'categories':[{'name':'passing','stats':[{'name':'yards','value':v} for v in values]}]}}}

def test_exact_stat_duplicates_only_and_no_unknown_to_zero():
 r=college_statistics('CFB',statistics([None,None]),'127')[0]
 assert r['feature_value']['statistics']['passing:yards'] is None
 assert r['feature_value']['identical_duplicate_statistics_collapsed']==1
 with pytest.raises(ValueError,match='conflicting'):college_statistics('CFB',statistics([1,2]),'127')
 with pytest.raises(ValueError,match='invalid'):college_statistics('CFB',statistics([float('nan')]),'127')

def test_official_document_cannot_claim_player_identity_or_publication():
 r=nba_official_document(b'%PDF-test','Report label\nName Out\nName Questionable','https://ak-static.cms.nba.com/referee/injury/report.pdf')[0]
 assert r['publication_time'] is None and not r['feature_value']['publication_clock_verified']
 assert r['feature_value']['player_identity_crosswalk'].startswith('unavailable')
 with pytest.raises(ValueError):nba_official_document(b'HTML','text','https://ak-static.cms.nba.com/referee/injury/report.pdf')

def test_actual_transition_append_only_and_unchanged_clock_poll_dedup(tmp_path):
 a=ObservationArchive(tmp_path/'store',approved_root=tmp_path)
 first=espn_injuries('NBA',injury('Questionable'),'2026-12-17T18:00Z');second=espn_injuries('NBA',injury('Out'),'2026-12-17T18:00Z')
 assert a.record_poll(b'first',first,source_id='fixture',source_url='https://example.test/source')['changed_count']==1
 assert a.record_poll(b'first',first,source_id='fixture',source_url='https://example.test/source')['changed_count']==0
 assert a.record_poll(b'changed',second,source_id='fixture',source_url='https://example.test/source')['changed_count']==1
 rows=a.observations();assert len(rows)==2 and rows[0]['feature_value']['status']['normalized_status']=='Questionable' and rows[1]['feature_value']['status']['normalized_status']=='Out'
 assert rows[1]['previous_observation_id']==rows[0]['observation_id']
