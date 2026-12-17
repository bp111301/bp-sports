from pathlib import Path
import importlib.util
import pandas as pd
import pytest
P=Path(__file__).parents[1]/'research/phase2b_20261216/football/features.py';s=importlib.util.spec_from_file_location('p2b_football',P);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def test_canonical_identity():
 assert m.identity('2024_01_ARI_BUF','ARI','BUF')
 assert not m.identity('2024_01_ARI_BUF','BUF','ARI')
 assert not m.identity('2024_01_BUF_BUF','BUF','BUF')
def test_same_day_and_future_are_not_history():
 f=pd.DataFrame({'event_date':['2024-01-01','2024-01-02','2024-01-03'],'team':['A']*3})
 assert len(m.previous_rows(f,'2024-01-02T23:00:00Z','A'))==1
 with pytest.raises(ValueError):m.previous_rows(f,'2024-01-02')
def test_missing_denominator_is_not_zero():
 assert m.safe_ratio(1,0) is None
 assert m.safe_ratio(float("nan"),5) is None
 assert m.safe_ratio(3,4)==.75

def fixture():
 return pd.DataFrame([{'game_id':1,'season':2024,'start_date':'2024-09-01T20:00Z','home_team_id':1,'away_team_id':2,'home_points':30,'away_points':20,'neutral_site':False,'venue_id':3,'home_classification':'fbs','away_classification':'fbs'}, {'game_id':2,'season':2024,'start_date':'2024-09-08T20:00Z','home_team_id':1,'away_team_id':2,'home_points':10,'away_points':40,'neutral_site':True,'venue_id':4,'home_classification':'fbs','away_classification':'fbs'}])
def test_target_score_perturbation_cannot_change_pregame():
 f=fixture();a=m.cfb_schedule_features(f);f.loc[1,['home_points','away_points']]=[999,0];b=m.cfb_schedule_features(f);pd.testing.assert_frame_equal(a,b)
 assert a.iloc[0].prior3_scoring_mean!=a.iloc[0].prior3_scoring_mean
 assert a.iloc[2].prior3_scoring_mean==30

def test_same_team_and_duplicates_block():
 f=fixture();f.loc[0,'away_team_id']=1
 with pytest.raises(ValueError):m.cfb_schedule_features(f)
 f=fixture();f.loc[1,'game_id']=1
 with pytest.raises(ValueError):m.cfb_schedule_features(f)

def test_partial_archive_gap_is_not_known_rest():
 d=m.cfb_schedule_features(fixture());assert d.rest_days.isna().all()
 assert d.iloc[2].observed_gap_days==7
 assert d.iloc[2].history_completeness=='unverified'
 assert m.cfb_schedule_features(fixture(),complete_team_seasons={(2024,'1')}).iloc[2].rest_days==6

def test_season_reset_does_not_carry_old_history():
 f=fixture();f.loc[1,'season']=2025;f.loc[1,'start_date']='2025-09-08T20:00Z'
 d=m.cfb_schedule_features(f);assert d.iloc[2].prior_games==0
 assert pd.isna(d.iloc[2].observed_gap_days)

@pytest.mark.parametrize('bad',[None,float('nan'),'',-1,0,1.2,'unknown'])
def test_missing_or_invalid_cfb_id_rejected(bad):
 f=fixture();f['home_team_id']=f.home_team_id.astype(object);f.loc[0,'home_team_id']=bad
 with pytest.raises(ValueError):m.cfb_schedule_features(f)

def test_boolean_strings_are_parsed_and_unknown_rejected():
 f=fixture();f['neutral_site']=f.neutral_site.astype(object);f.loc[0,'neutral_site']='false'
 assert m.cfb_schedule_features(f).iloc[0].neutral_site==False
 f.loc[0,'neutral_site']='maybe'
 with pytest.raises(ValueError):m.cfb_schedule_features(f)

def test_date_only_is_not_midnight_kickoff():
 r=m.cfb_time_semantics('2024-08-31')
 assert r['event_time'] is None
 assert r['event_date_granularity']=='date_only'
 assert not r['exact_event_timestamp_available']
 assert not r['precise_asof_eligible']
 with pytest.raises(ValueError):m.cfb_time_semantics('2024-08-31T12:00:00')


def test_advanced_passing_excludes_target_and_future():
 p=P.with_name('cfb_advanced.py');spec=importlib.util.spec_from_file_location('p2b_cfb_advanced',p);a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
 target=fixture();schedule=target.rename(columns={'home_team_id':'home_id','away_team_id':'away_id'})
 passing=pd.DataFrame([dict(game_id=1,season=2024,pos_team_id=1,Comp=5,Att=10,Sck=1,EPA=2.,CPOE=.1),dict(game_id=2,season=2024,pos_team_id=1,Comp=8,Att=10,Sck=1,EPA=999.,CPOE=.9)])
 one,_,_=a.construct(passing,schedule,target);passing.loc[1,['EPA','CPOE']]=[-999.,-.9];two,_,_=a.construct(passing,schedule,target)
 pd.testing.assert_frame_equal(one,two)
 assert one.iloc[2].prior3_epa_per_dropback==2/11
 passing.loc[0,'pos_team_id']=999
 _,excluded,accepted=a.construct(passing,schedule,target)
 assert len(excluded)==1 and accepted==1

def advanced_fixture():
 p=P.with_name('cfb_advanced.py');spec=importlib.util.spec_from_file_location('p2b_cfb_advanced_guard',p);a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
 t=fixture();schedule=t.rename(columns={'home_team_id':'home_id','away_team_id':'away_id'})
 rows=pd.DataFrame([dict(game_id=1,season=2024,pos_team_id=1,passer_player_name='source_a',Comp=5,Att=10,Sck=1,EPA=2.,CPOE=.1),dict(game_id=1,season=2024,pos_team_id=1,passer_player_name='source_b',Comp=0,Att=0,Sck=1,EPA=-3.,CPOE=float('nan'))])
 return a,rows,schedule,t

def test_sack_only_legitimate_and_zero_weight_cpoe_unknown():
 a,p,s,t=advanced_fixture();d,reject,n=a.construct(p,s,t)
 assert n==2 and not reject
 assert d.iloc[2].prior3_epa_per_dropback==-1/12
 assert d.iloc[2].prior3_sack_rate==2/12
 assert d.iloc[2].prior3_cpoe==.1
 p.loc[1,['Sck','EPA']]=[0,float('nan')]
 d,_,_=a.construct(p,s,t)
 assert pd.isna(d.iloc[2].prior3_epa_per_dropback)
 assert d.iloc[2].prior3_cpoe==.1

def test_invalid_partial_team_game_is_labeled_and_not_partially_summed():
 a,p,s,t=advanced_fixture();p.loc[1,'Comp']=3
 d,reject,n=a.construct(p,s,t)
 assert len(reject)==1
 assert pd.isna(d.iloc[2].prior3_completion_rate)
 assert d.iloc[2].prior_history_quality=='invalid_source_team_game'

@pytest.mark.parametrize('clock',['2024-09-01','2024-09-01T20:00:00'])
def test_advanced_schedule_never_localizes_missing_timezone(clock):
 a,p,s,t=advanced_fixture();s.loc[0,'start_date']=clock
 with pytest.raises(ValueError,match='aware source'):a.construct(p,s,t)

def test_duplicate_passing_rows_not_silently_deduped():
 a,p,s,t=advanced_fixture()
 with pytest.raises(ValueError,match='duplicate'):a.construct(pd.concat([p,p.iloc[:1]],ignore_index=True),s,t)
