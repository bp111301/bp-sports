import numpy as np
import pandas as pd
import pytest
from research.phase2c_20261217.football.research import chronological_ratings,strict_feature_check,FrozenLogit,fit_calibrator,calibrate,attach_pairs
from research.phase2c_20261217.football.safeguards import guarded_prediction

def schedule():
 return pd.DataFrame([{'game_id':'a','event_time':'2024-09-01T18:00:00Z','season':2024,'home_id':'1','away_id':'2','home_score':20,'away_score':10,'neutral':False,'completed':True},{'game_id':'b','event_time':'2024-09-08T18:00:00Z','season':2024,'home_id':'1','away_id':'3','home_score':30,'away_score':7,'neutral':False,'completed':True},{'game_id':'c','event_time':'2024-09-15T18:00:00Z','season':2024,'home_id':'1','away_id':'2','home_score':10,'away_score':20,'neutral':True,'completed':True}])

def test_target_and_future_outcomes_cannot_change_earlier_features():
 s=schedule();a=chronological_ratings(s,20,50);s.loc[1:,'home_score']=1000;b=chronological_ratings(s,20,50)
 cols=['rating_diff','margin_diff','opponent_adjusted_diff','history_count_diff','history_max_day']
 pd.testing.assert_frame_equal(a.loc[:1,cols],b.loc[:1,cols]);assert a.loc[2,'margin_diff']!=b.loc[2,'margin_diff']

def test_same_day_games_never_update_each_other():
 s=schedule();s.loc[1,'event_time']='2024-09-01T23:00:00Z';a=chronological_ratings(s,20,50);assert a.loc[1,'history_count_diff']==0;assert a.loc[1,'rating_diff']==0

def test_cancelled_games_do_not_enter_rating_or_history():
 s=schedule();s.loc[0,'completed']=False;a=chronological_ratings(s,20,50);assert a.loc[1,'history_count_diff']==0;assert a.loc[1,'rating_diff']==0

def test_neutral_home_effect_and_duplicate_identity():
 a=chronological_ratings(schedule(),20,50);assert a.loc[2,'home_advantage']==0
 s=schedule();s.loc[0,'away_id']='1'
 with pytest.raises(ValueError,match='same team'):chronological_ratings(s,20,50)
 with pytest.raises(ValueError,match='duplicate'):chronological_ratings(pd.concat([schedule(),schedule()]),20,50)

def test_season_reset_does_not_retain_recent_margin_history():
 s=schedule();s.loc[2,'season']=2025;s.loc[2,'event_time']='2025-09-01T18:00:00Z';a=chronological_ratings(s,20,50);assert a.loc[2,'margin_diff']==0;assert a.loc[2,'history_max_day'] is None

def test_source_feature_clock_rejects_same_day_or_future():
 f=pd.DataFrame({'day':['2024-09-08T18:00:00Z'],'history':['2024-09-08T01:00:00Z']})
 with pytest.raises(ValueError,match='target/future'):strict_feature_check(f,'day','history')
 f.loc[0,'history']='2024-09-01T20:00:00Z';strict_feature_check(f,'day','history')

def fit():
 x=pd.DataFrame({'base':[-2.,-1.,1.,2.,0.,3.],'extra':[0.,1.,0.,1.,np.nan,1.]});y=np.array([0,0,1,1,0,1]);return FrozenLogit().fit(x,y),x

def test_preprocessing_uses_training_only_and_frozen_replay():
 model,x=fit();before=model.freeze();probe=pd.DataFrame({'base':[10000.],'extra':[np.nan]});p=model.predict(probe);assert model.freeze()==before
 freeze=before;a=model.imputer.transform(x);manual=1/(1+np.exp(-(((a-np.array(freeze['scaler_mean']))/np.array(freeze['scaler_scale']))@np.array(freeze['coef'])+freeze['intercept'])));np.testing.assert_allclose(model.predict(x),manual);assert np.isfinite(p).all()

def test_separate_calibrator_is_frozen_after_fit():
 c=fit_calibrator(np.array([.1,.2,.8,.9]),np.array([0,1,1,1]));before=c.copy();p=calibrate(np.array([.3,.7]),c);assert c==before;assert np.isfinite(p).all();assert c['calibration_samples']==4

def test_missing_stale_identity_guards():
 model,x=fit();probe=x.iloc[:3].copy();probe.loc[probe.index[0],'extra']=np.nan
 p,reason=guarded_prediction(model,probe,[.4,.5,.6],['extra'],history_age_days=[0,36,0],identity_valid=[True,True,False]);assert p[0]==.4 and p[1]==.5 and np.isnan(p[2]);assert list(reason)==['missing_control','stale_control','invalid_identity']

def test_exact_orientation_and_duplicate_feature_rows():
 games=pd.DataFrame({'game_id':['1'],'home_id':['a'],'away_id':['b']});f=pd.DataFrame({'game_id':['1','1'],'team':['a','b'],'v':[3.,1.]});r=attach_pairs(games,f,'team',['v']);assert r.loc[0,'v_diff']==2
 with pytest.raises(ValueError,match='duplicate'):attach_pairs(games,pd.concat([f,f]),'team',['v'])

def test_existing_experiment_directory_refuses_overwrite(tmp_path,monkeypatch):
 from research.phase2c_20261217.football import research
 monkeypatch.setattr(research,'OUT',tmp_path)
 marker=tmp_path/'existing.json';marker.write_text('{"preserve":true}')
 with pytest.raises(FileExistsError,match='immutable'):research.run()
 assert marker.read_text()=='{"preserve":true}'
