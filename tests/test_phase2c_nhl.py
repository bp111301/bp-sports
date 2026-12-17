"""Meaningful leakage and operational guards for independent NHL research."""
import copy
import json
import numpy as np
import pandas as pd
import pytest
from research.phase2c_20261217.nhl_research import (extract_shots,pregame_features,SHOTCOLS,BASE,GEOM,fit_model,guarded_prediction,dump,stamp,PROTOCOL)

def game(gid,date,score=(2,1)):
    return {'id':gid,'startTimeUTC':date+'T20:00:00Z','homeTeam':{'id':1,'score':score[0]},'awayTeam':{'id':2,'score':score[1]},'neutralSite':False,'plays':[{'eventId':1,'sortOrder':1,'periodDescriptor':{'number':1,'periodType':'REG'},'timeInPeriod':'01:00','situationCode':'1551','homeTeamDefendingSide':'left','typeDescKey':'shot-on-goal','details':{'xCoord':70,'yCoord':10,'eventOwnerTeamId':1,'shotType':'wrist'}},{'eventId':2,'sortOrder':2,'periodDescriptor':{'number':1,'periodType':'REG'},'timeInPeriod':'01:05','situationCode':'1551','homeTeamDefendingSide':'left','typeDescKey':'goal','details':{'xCoord':-70,'yCoord':-10,'eventOwnerTeamId':2,'shotType':'snap'}}], '_goalies':{1:[25,1],2:[30,2]}}

def features(games):
    shots=sum([extract_shots(g)[0] for g in games],[])
    return pregame_features(copy.deepcopy(games),shots,np.repeat(.1,len(shots)))

def test_goal_specific_payload_is_never_a_feature():
    g=game(1,'2024-10-22');a=extract_shots(g)[0][0];g['plays'][0]['details'].update(homeScore=99,awayScore=0,scoringPlayerTotal=72,goalieInNetId=999999)
    g['plays'][0]['typeDescKey']='goal';b=extract_shots(g)[0][0]
    assert a['goal']==0 and b['goal']==1
    assert [a[c] for c in SHOTCOLS]==[b[c] for c in SHOTCOLS]

def test_attacking_net_orientation_changes_only_legal_geometry():
    g=game(1,'2024-10-22');a=extract_shots(g)[0][0];g['plays'][0]['homeTeamDefendingSide']='right';b=extract_shots(g)[0][0]
    assert b['distance']>a['distance']

def test_geometry_empty_net_and_duplicate_eligibility():
    g=game(1,'2024-10-22');g['plays'][0]['details']['xCoord']=np.nan
    rows,exc=extract_shots(g);assert len(rows)==1 and exc['geometry_or_orientation']==1
    g=game(1,'2024-10-22');g['plays'][0]['situationCode']='0651';rows,exc=extract_shots(g);assert len(rows)==1 and exc['empty_net_or_unknown_manpower']==1
    g=game(1,'2024-10-22');g['plays'][1]['eventId']=1
    with pytest.raises(ValueError,match='Duplicate'):extract_shots(g)

def test_shootouts_blocked_attempts_not_mislabeled_negative_shots():
    g=game(1,'2024-10-22');g['plays'][0]['typeDescKey']='blocked-shot';g['plays'][1]['periodDescriptor']['periodType']='SO'
    rows,exc=extract_shots(g);assert rows==[] and exc['blocked_attempts']==1

def test_unknown_shot_owner_is_rejected_not_guessed():
    g=game(1,'2024-10-22');g['plays'][0]['details']['eventOwnerTeamId']=72
    with pytest.raises(ValueError,match='Unknown'):extract_shots(g)

def test_target_and_future_results_cannot_change_earlier_predictions():
    gs=[game(i,'2024-10-'+d) for i,d in enumerate(['21','22','23','24'],1)]
    x=features(gs);gs[2]['homeTeam']['score']=30;gs[3]['homeTeam']['score']=40;gs[2]['_goalies'][1]=[70,30]
    y=features(gs)
    pd.testing.assert_frame_equal(x.iloc[:3][BASE+GEOM],y.iloc[:3][BASE+GEOM])

def test_whole_day_and_24_hour_source_embargo():
    gs=[game(i,'2024-10-'+d) for i,d in enumerate(['21','22','23','24'],1)];x=features(gs)
    assert x.loc[0,'source_max_date_home'] is None
    assert x.loc[1,'source_max_date_home'] is None
    assert x.loc[2,'source_max_date_home']=='2024-10-21'
    assert x.loc[3,'source_max_date_home']=='2024-10-22'

def test_same_day_games_do_not_feed_each_other():
    gs=[game(1,'2024-10-21'),game(2,'2024-10-21'),game(3,'2024-10-24')];x=features(gs);assert x.loc[0,'elo_diff']==x.loc[1,'elo_diff'];assert np.isnan(x.loc[1,'distance_diff'])

def test_target_actual_goalie_identity_is_not_required():
    gs=[game(1,'2024-10-21'),game(2,'2024-10-24')];x=features(gs);gs[1]['_goalies']={1:[3,3],2:[99,0]};y=features(gs)
    pd.testing.assert_series_equal(x['goalie_sv_diff'],y['goalie_sv_diff'])

def test_invalid_team_identity_blocks_and_missing_features_remain_finite():
    x=pd.DataFrame({'elo_diff':[0,1,-1,0.2],'rest_diff':[0,1,-1,2],'home_team_id':[1]*4,'away_team_id':[2]*4})
    m=fit_model(x[['elo_diff','rest_diff']],[0,1,0,1]);x.loc[0,'rest_diff']=np.nan
    assert np.isfinite(guarded_prediction(m,x,['elo_diff','rest_diff'])).all()
    x.loc[0,'away_team_id']=1
    with pytest.raises(ValueError,match='Invalid identities'):guarded_prediction(m,x,['elo_diff','rest_diff'])

def test_write_once_outputs_and_timezone_validation(tmp_path):
    p=tmp_path/'result.json';dump(p,{'ok':1})
    with pytest.raises(FileExistsError):dump(p,{'ok':2})
    assert json.loads(p.read_text())=={'ok':1}
    with pytest.raises(ValueError,match='Naive'):stamp('2024-10-21')

def test_locked_protocol_separates_calibration_and_evaluation():
    p=json.loads(PROTOCOL.read_text());s=p['team_splits'];assert s['train_end_exclusive']<s['validation_end_exclusive']<s['calibration_end_exclusive']<s['evaluation_end_exclusive'];assert 'guard days' in p['shot_calibration_embargo'];assert s['train_end_exclusive']<s['validation_start'];assert s['validation_end_exclusive']<s['calibration_start'];assert s['calibration_end_exclusive']<s['evaluation_start']


def test_out_of_scope_canonical_ids_are_blocked():
    x=pd.DataFrame({'elo_diff':[0.,1.,-1.,.2],'home_team_id':[1]*4,'away_team_id':[2]*4});m=fit_model(x[['elo_diff']],[0,1,0,1]);x.loc[0,'away_team_id']=999
    with pytest.raises(ValueError,match='Invalid identities'):guarded_prediction(m,x,['elo_diff'])

def test_frozen_bundle_replays_without_sklearn_or_refitting():
    from research.phase2c_20261217.nhl_research import fitted_bundle
    from research.phase2c_20261217.nhl_supplement import frozen_probability
    x=pd.DataFrame({'x':[1.,2.,np.nan,4.],'z':[0.,2.,3.,4.]});m=fit_model(x,[0,0,1,1]);p=frozen_probability({'weights':fitted_bundle(m,['x','z'])},x)
    np.testing.assert_allclose(p,m.predict_proba(x)[:,1],atol=1e-12)
