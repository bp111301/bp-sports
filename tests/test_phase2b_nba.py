import importlib.util
from pathlib import Path
import pandas as pd
import pytest
s=importlib.util.spec_from_file_location('nba2b',Path(__file__).parents[1]/'research/phase2b_20261216/nba/features.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def fixture():
 return pd.DataFrame([dict(season=2025,team_id=1,opponent_team_id=2,athlete_id=10,game_id=i,game_date=f'2025-01-{day:02d}',game_date_time=f'2025-01-{day:02d}T20:00:00Z',minutes=mins,points=20,field_goals_attempted=10,free_throws_attempted=4,turnovers=2,home_away='home') for i,day,mins in [(1,1,20),(2,3,30),(3,3,90),(4,5,40)]])
def test_target_and_same_day_minutes_excluded():
 d=fixture();a=m.profiles(d);assert a.loc[a.game_id==2,'prior_minutes_mean5'].item()==20;assert a.loc[a.game_id==3,'prior_minutes_mean5'].item()==20
 d.loc[d.game_id==2,'minutes']=999;b=m.profiles(d);assert b.loc[b.game_id==2,'prior_minutes_mean5'].item()==20
 assert a.loc[a.game_id==1,'prior_minutes_mean5'].isna().all()
def test_identity_and_duplicate_rejected():
 d=fixture()
 with pytest.raises(ValueError):m.profiles(pd.concat([d,d.iloc[:1]]))
 d.loc[0,'opponent_team_id']=1
 with pytest.raises(ValueError):m.profiles(d)
 with pytest.raises(ValueError):m.canonical_player('name-only')
def test_state_unknown_not_probability():
 assert m.availability_state('Questionable')=='questionable';assert m.availability_state(None)=='unknown'
def test_replacement_conserves_minutes_and_blocks_unknown():
 d=m.redistribute_minutes({'a':30,'b':20,'c':10},{'a'});assert sum(d.values())==60 and d['a']==0
 with pytest.raises(ValueError):m.redistribute_minutes({'a':30},{'a'})
 with pytest.raises(ValueError):m.redistribute_minutes({'a':30},{'unknown'})

def test_asof_does_not_infer_target_participation_or_future_minutes():
 d=fixture();r=m.asof_player_profile(d,10,1,'2025-01-03T22:00:00Z');assert r['minutes_mean5']==20 and r['target_roster_known'] is False
 assert m.asof_player_profile(d,999,1,'2025-01-03T22:00:00Z')['minutes_mean5'] is None
 with pytest.raises(ValueError):m.asof_player_profile(d,10,1,'2025-01-03')

def test_late_local_date_future_utc_event_not_used():
 d=fixture().iloc[:2].copy();d.loc[d.game_id==2,['game_date','game_date_time']]=['2025-01-02','2025-01-02T22:00:00-05:00']
 assert m.asof_player_profile(d,10,1,'2025-01-03T01:00:00Z')['minutes_mean5']==20
 d.loc[d.game_id==2,'minutes']=999
 assert m.asof_player_profile(d,10,1,'2025-01-03T23:00:00Z')['minutes_mean5']==20

@pytest.mark.parametrize('clock',[None,'2025-01-01','2025-01-01T20:00:00'])
def test_missing_or_naive_event_clocks_rejected(clock):
 d=fixture();d.loc[0,'game_date_time']=clock
 with pytest.raises(ValueError):m.profiles(d)
 with pytest.raises(ValueError):m.asof_player_profile(d,10,1,'2025-01-05T22:00:00Z')

def test_same_player_same_game_two_teams_rejected():
 d=fixture();extra=d.iloc[:1].copy();extra['team_id']=3
 with pytest.raises(ValueError,match='ownership'):m.profiles(pd.concat([d,extra]))

def test_transfer_and_season_do_not_inherit_old_team_history():
 d=fixture();d.loc[d.game_id==2,'team_id']=3;d.loc[d.game_id==3,'season']=2026
 z=m.profiles(d)
 assert z.loc[z.game_id.isin([2,3]),'prior_minutes_mean5'].isna().all()
 with pytest.raises(ValueError,match='season'):m.asof_player_profile(d,10,1,'2026-01-01T00:00:00Z')
 assert m.asof_player_profile(d,10,1,'2026-01-01T00:00:00Z',season=2026)['minutes_mean5']==90
