import copy,json
import numpy as np
import pandas as pd
import pytest
from research.phase2c_20261217.cbb import build_features,fit_model,serialize,write_json,prepare,metrics,paired

def game(gid,day,h=1,a=2,hs=70,as_=60):
    base={'game_id':gid,'game_date_time':pd.Timestamp(day,tz='UTC'),'season':2024,'season_type':2,'field_goals_attempted':60,'field_goals_made':25,'three_point_field_goals_made':5,'offensive_rebounds':10,'defensive_rebounds':20,'turnovers':10,'free_throws_attempted':15}
    return [dict(base,team_id=h,opponent_team_id=a,team_home_away='home',team_score=hs,opponent_team_score=as_),dict(base,team_id=a,opponent_team_id=h,team_home_away='away',team_score=as_,opponent_team_score=hs)]

def fixture():return pd.DataFrame(game(1,'2023-11-01')+game(2,'2023-11-02')+game(3,'2023-11-03')+game(4,'2023-11-05'))

def test_strict_full_previous_day_embargo():
    f=build_features(fixture());assert f.home_prior_games.tolist()==[0,0,1,3]
    assert f.cutoff.str.endswith('+00:00').all()

def test_target_and_future_stats_cannot_change_prior_features():
    d=fixture();baseline=build_features(d);changed=d.copy();changed.loc[changed.game_id>=3,'team_score']+=20;changed.loc[changed.game_id>=3,'opponent_team_score']+=20
    current=build_features(changed);cols=['elo_diff','off_diff','adj_off_diff','efg_diff','history_min']
    pd.testing.assert_frame_equal(baseline.loc[:2,cols],current.loc[:2,cols])

def test_same_day_batch_no_outcome_update():
    d=pd.DataFrame(game(1,'2023-11-01')+game(2,'2023-11-01',h=1,a=3)+game(3,'2023-11-03'))
    f=build_features(d);assert f.home_prior_games.iloc[0]==f.home_prior_games.iloc[1]==0

def test_unknown_neutral_never_invented():
    f=build_features(fixture());assert set(f.venue_class)=={'unknown'};assert f.provider_neutral.isna().all()

def test_invalid_identity_and_pair_orientation_fail_closed():
    d=fixture();d.loc[0,'opponent_team_id']=999
    with pytest.raises(ValueError):build_features(d)
    d=fixture();d.loc[0,'team_home_away']='away'
    with pytest.raises(ValueError):build_features(d)

def test_naive_clock_and_duplicate_fail_closed():
    d=fixture();d['game_date_time']=pd.to_datetime(d.game_date_time).dt.tz_localize(None)
    with pytest.raises(ValueError):build_features(d)
    with pytest.raises(ValueError):build_features(pd.concat([fixture(),fixture().iloc[:1]]))

def test_train_only_imputation_and_serialized_predictions():
    X=pd.DataFrame({'a':[1.,2.,np.nan,4.,5.,6.],'b':[2.,3.,4.,5.,6.,7.]});y=[0,0,1,1,1,0];m=fit_model(X,y);s=serialize(m,list(X));held=pd.DataFrame({'a':[1000.,np.nan],'b':[2000.,2.]});pred=m.predict_proba(held)[:,1]
    x=held.to_numpy();miss=np.isnan(x);x=np.where(miss,np.asarray(s['imputer_statistics']),x);x=np.concatenate([x,miss[:,s['missing_indicator_features']]],axis=1);z=(x-s['scaler_mean'])/s['scaler_scale'];manual=1/(1+np.exp(-(z@np.asarray(s['logistic_coefficients'])+s['logistic_intercept'])))
    assert np.allclose(pred,manual);assert m.steps[0][1].statistics_[0]==4.

def test_immutable_outputs_and_paired_identity(tmp_path):
    p=tmp_path/'v.json';write_json(p,{'x':1})
    with pytest.raises(FileExistsError):write_json(p,{'x':2})
    d=paired([0,1,0,1],[.2,.7,.3,.9],[.2,.7,.3,.9],['2024-02-01','2024-02-02','2024-02-08','2024-02-09'],draws=20)
    assert d['accuracy_delta']==d['brier_delta']==d['log_loss_delta']==0


def test_paired_accepts_series_cutoffs():
    a=paired([0,1],[.2,.8],[.3,.7],pd.Series(['2024-02-01','2024-02-08']),draws=10)
    assert a['weeks']==2 and a['brier_delta']<0


def test_missing_source_identity_and_stale_fail_closed():
    from research.phase2c_20261217.cbb import guarded_predict
    for flags in [dict(identity_valid=False,source_available=True,source_age_hours=1),dict(identity_valid=True,source_available=False,source_age_hours=1),dict(identity_valid=True,source_available=True,source_age_hours=None),dict(identity_valid=True,source_available=True,source_age_hours=73)]:
        r=guarded_predict(None,None,**flags);assert r['status']=='blocked' and r['probabilities'] is None
