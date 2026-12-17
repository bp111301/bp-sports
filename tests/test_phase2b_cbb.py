import importlib.util
from pathlib import Path
import pytest
p=Path(__file__).parents[1]/'research/phase2b_20261216/cbb/features.py';s=importlib.util.spec_from_file_location('phase2b_cbb',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def test_neutral_venue_conflict_and_missing_evidence():
 assert m.venue_classification('1','1','2',True)['classification']=='unknown'
 assert m.venue_classification('3','1','2',True)['classification']=='unknown'
 assert m.venue_classification('3','1','2',True,independent_affiliation_verified=True,affiliation_evidence={'source_uri':'https://official.example/arena','raw_payload_hash':'a'*64})['classification']=='true_neutral'
 assert m.venue_classification('1','1','2',False,independent_affiliation_verified=True,affiliation_evidence={'source_uri':'https://official.example/arena','raw_payload_hash':'a'*64})['classification']=='true_home'
def row(id,date,points=10,season=2025):return dict(event_id=id,event_time=date,season=season,home_id='A',away_id='B',home_points=points,away_points=4,final=True)
def test_current_future_same_day_and_season_do_not_leak():
 a=row('1','2024-11-01T10:00:00Z');b=row('2','2024-11-01T22:00:00Z');c=row('3','2024-11-03T22:00:00Z');future=row('4','2025-11-03T22:00:00Z',999,2026)
 result=m.rolling_features([future,c,b,a]);assert result[1]['home_prior_points_mean'] is None
 assert result[2]['home_prior_points_mean']==10 and result[3]['home_prior_points_mean'] is None
 c['home_points']=999;assert m.rolling_features([a,b,c])[2]['home_prior_points_mean']==10
 assert result[2]['home_rest_days'] is None
 assert result[2]['home_observed_gap_days']==1
def test_timestamp_and_roster_unknown_fail_honestly():
 with pytest.raises(ValueError):m.aware('2024-11-01')
 assert m.player_continuity(None,['1']) is None
 assert m.player_continuity(['1','2'],['2','3'])==.5

def test_duplicate_and_missing_identity_blocks():
 a=row('1','2024-11-01T10:00:00Z')
 with pytest.raises(ValueError,match='Duplicate'):m.rolling_features([a,a])
 for k in ['event_id','home_id','away_id']:
  b=dict(a);b[k]=None
  with pytest.raises(ValueError,match='Missing'):m.rolling_features([b])
 b=dict(a);b['away_id']=b['home_id']
 with pytest.raises(ValueError,match='Same'):m.rolling_features([b])
def test_venue_requires_neutral_bool_and_provenance():
 assert m.venue_classification('1','1','2',None,independent_affiliation_verified=True)['classification']=='unknown'
 assert m.venue_classification('1','1','2',False,independent_affiliation_verified=True)['classification']=='unknown'
def test_nested_id_and_reschedule_clock_conflict():
 import copy
 e={'id':'1','date':'2024-11-01T10:00:00Z','competitions':[{'id':'1','date':'2024-11-01T10:00:00Z','competitors':[{'id':'2','homeAway':'home','team':{'id':'2'}},{'id':'3','homeAway':'away','team':{'id':'3'}}]}]}
 assert m.normalize_event(e)['home_id']=='2'
 b=copy.deepcopy(e);b['competitions'][0]['competitors'][0]['team']['id']='4'
 with pytest.raises(ValueError,match='Nested'):m.normalize_event(b)
 b=copy.deepcopy(e);b['competitions'][0]['date']='2024-11-01T11:00:00Z'
 with pytest.raises(ValueError,match='clock'):m.normalize_event(b)

def fullseason_module():
 p=Path(__file__).parents[1]/'research/phase2b_20261216/cbb/fullseason.py';s=importlib.util.spec_from_file_location('phase2b_cbb_full',p);a=importlib.util.module_from_spec(s);s.loader.exec_module(a);return a

def box(game,date,score=10):
 return dict(game_id=game,team_id=1,opponent_team_id=2,game_date_time=date,season=2024,field_goals_attempted=10.,offensive_rebounds=2.,turnovers=2.,free_throws_attempted=0.,team_score=score,opponent_team_score=8.,team_home_away='home')

def pair_rows(rows):
 result=[]
 for r in rows:
  q=dict(r);q.update(team_id=r['opponent_team_id'],opponent_team_id=r['team_id'],team_score=r['opponent_team_score'],opponent_team_score=r['team_score'],team_home_away='away');result.extend([r,q])
 return result

def test_fullseason_efficiency_excludes_current_future_and_missing_denominator():
 import pandas as pd
 a=fullseason_module();rows=[box(1,'2023-11-01T12:00:00Z'),box(2,'2023-11-01T20:00:00Z'),box(3,'2023-11-03T20:00:00Z',999)]
 f=a.prior_efficiency(pd.DataFrame(pair_rows(rows)));assert pd.isna(f.iloc[2].prior_off_eff);assert f.iloc[4].prior_off_eff==100
 rows[0]['field_goals_attempted']=float('nan');rows[1]['field_goals_attempted']=float('nan');g=a.prior_efficiency(pd.DataFrame(pair_rows(rows)));assert pd.isna(g.iloc[4].prior_off_eff)

def test_fullseason_duplicates_unknown_ids_and_clock_fail():
 import pandas as pd
 a=fullseason_module();r=box(1,'2023-11-01T12:00:00Z')
 with pytest.raises(ValueError,match='Duplicate'):a.prior_efficiency(pd.DataFrame([r,r]))
 r['game_date_time']='2023-11-01T12:00:00'
 with pytest.raises(ValueError,match='Naive'):a.prior_efficiency(pd.DataFrame([r]))
 r['team_id']=None
 with pytest.raises(ValueError,match='Missing provider'):a.prior_efficiency(pd.DataFrame([r]))

def test_fullseason_known_pair_conflicts_rejected_before_features():
 import pandas as pd
 a=fullseason_module();r=box(1,'2023-11-01T12:00:00Z')
 for field,value,reason in [('opponent_team_id',999,'opponent'),('team_score',999,'score'),('game_date_time','2023-11-02T12:00:00Z','clock'),('team_home_away','home','orientation')]:
  rows=pair_rows([dict(r)]);rows[1][field]=value
  with pytest.raises(ValueError,match=reason):a.prior_efficiency(pd.DataFrame(rows))

def test_fullseason_negative_counts_and_zero_possessions_remain_unknown():
 import pandas as pd
 a=fullseason_module()
 for field,value in [('field_goals_attempted',-1),('field_goals_attempted',float('inf')),('field_goals_attempted',0)]:
  rows=[box(1,'2023-11-01T12:00:00Z'),box(2,'2023-11-03T12:00:00Z')];rows[0][field]=value
  f=a.prior_efficiency(pd.DataFrame(pair_rows(rows)));assert pd.isna(f.iloc[2].prior_off_eff)
