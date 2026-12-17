from collections import defaultdict,deque
import numpy as np
import pandas as pd
import pytest
from research.phase2c_20261217.nba import build_features,player_summary,fit_model,apply,immutable_json,paired,BASE,PLAYER,ROT

def fixture():
 games=[];players=[]
 for n,day in enumerate(['2023-01-01','2023-01-02','2023-01-03','2023-01-04']):
  t=pd.Timestamp(day,tz='UTC')
  games.append(dict(game_id=n+1,season=2023,home=1,away=2,home_score=100+n,away_score=90,time=t+pd.Timedelta(hours=20),day=t))
  for team,opp,a in [(1,2,11),(2,1,22)]:
   players.append(dict(game_id=n+1,season=2023,team_id=team,opponent_team_id=opp,athlete_id=a,minutes=30.,points=20.,rebounds=5.,assists=4.,turnovers=2.,field_goals_attempted=15.,free_throws_attempted=5.))
 return pd.DataFrame(players),pd.DataFrame(games)

def test_full_intervening_day_embargo_and_future_outcome():
 p,g=fixture();a=build_features(p,g);p2=p.copy();g2=g.copy();p2.loc[p2.game_id.eq(2),'points']=9999.;g2.loc[g2.game_id.eq(2),'home_score']=9999;b=build_features(p2,g2)
 cols=BASE+PLAYER+ROT
 assert a.loc[a.game_id.eq(3),cols].equals(b.loc[b.game_id.eq(3),cols])
 assert a.loc[a.game_id.eq(2),'cold_start'].item()==1
 assert a.loc[a.game_id.eq(3),'prior_source_max_day'].item()==pd.Timestamp('2023-01-01',tz='UTC')
 assert a.loc[a.game_id.eq(4),'margin_diff'].item()!=b.loc[b.game_id.eq(4),'margin_diff'].item()

def test_target_participant_changes_do_not_define_pregame_roster():
 p,g=fixture();a=build_features(p,g);p2=p.copy();p2.loc[p2.game_id.eq(3),'athlete_id']+=1000;b=build_features(p2,g)
 assert a.loc[a.game_id.eq(3),PLAYER+ROT].equals(b.loc[b.game_id.eq(3),PLAYER+ROT])

def test_last_observed_transfer_removes_old_team_profile():
 h=defaultdict(lambda:deque(maxlen=5));day=pd.Timestamp('2023-01-01',tz='UTC')
 h[(2023,1,11)].append(dict(day=day,minutes=30,points=20,rebounds=5,assists=5,turnovers=2,field_goals_attempted=15,free_throws_attempted=5))
 result=player_summary(h,{(2023,11):2},2023,1,day+pd.Timedelta(days=3));assert np.isnan(result['roster_size'])

def test_stale_profile_becomes_unknown_not_zero():
 h=defaultdict(lambda:deque(maxlen=5));day=pd.Timestamp('2023-01-01',tz='UTC')
 h[(2023,1,11)].append(dict(day=day,minutes=np.nan,points=np.nan,rebounds=np.nan,assists=np.nan,turnovers=np.nan,field_goals_attempted=np.nan,free_throws_attempted=np.nan))
 result=player_summary(h,{(2023,11):1},2023,1,day+pd.Timedelta(days=3));assert result['minute_missing']==1 and np.isnan(result['pts36'])
 assert np.isnan(player_summary(h,{(2023,11):1},2023,1,day+pd.Timedelta(days=15))['roster_size'])

def test_same_day_profile_rejected():
 h=defaultdict(lambda:deque(maxlen=5));day=pd.Timestamp('2023-01-01',tz='UTC');h[(2023,1,11)].append(dict(day=day))
 with pytest.raises(ValueError,match='leakage'):player_summary(h,{(2023,11):1},2023,1,day)

def test_train_only_imputation_and_calibration_not_evaluation():
 train=pd.DataFrame({'x':[0.,1.,2.,np.nan]*10,'y':[0,0,1,1]*10});cal=pd.DataFrame({'x':[0.,2.]*10,'y':[0,1]*10});m,c=fit_model(train,cal,['x']);stats=m.steps[0][1].statistics_.copy();coef=m.steps[-1][1].coef_.copy();pred=apply(m,c,pd.DataFrame({'x':[1e6,np.nan]}),['x']);assert np.isfinite(pred).all();assert np.array_equal(stats,m.steps[0][1].statistics_);assert np.array_equal(coef,m.steps[-1][1].coef_)

def test_immutable_model_outputs(tmp_path):
 p=tmp_path/'spec.json';immutable_json(p,{'version':1})
 with pytest.raises(FileExistsError):immutable_json(p,{'version':2})

def test_paired_identical_models_zero_delta():
 p=np.array([.2,.8,.3,.9]);r=paired([0,1,1,1],p,p,pd.date_range('2023-01-01',periods=4,tz='UTC'));assert r['accuracy_delta']==0 and r['brier_delta_ci95']==[0,0]

def test_locked_json_replays_exact_model(tmp_path):
 from research.phase2c_20261217.nba import lock_model
 from research.phase2c_20261217.nba_replay import replay
 train=pd.DataFrame({'x':[0.,1.,2.,np.nan]*10,'y':[0,0,1,1]*10});cal=pd.DataFrame({'x':[0.,2.]*10,'y':[0,1]*10});m,c=fit_model(train,cal,['x']);p=tmp_path/'model.json';lock_model(m,c,['x'],p);test=pd.DataFrame({'x':[.3,2.,np.nan]});a,b=apply(m,c,test,['x']);ra,rb=replay(p,test);assert np.allclose(a,ra,atol=1e-14) and np.allclose(b,rb,atol=1e-14)


def test_invalid_team_identity_rejected_before_inference(tmp_path):
 from research.phase2c_20261217.nba_replay import replay
 with pytest.raises(ValueError,match='identity'):replay(tmp_path/'not_read.json',pd.DataFrame({'home':[999], 'away':[2]}))
