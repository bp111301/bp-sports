from research.phase2b_20261216.nhl.features import rolling,normalize
import pytest

def row(day,near=.2):return dict(team_id=55,date=day,game_id=day,near_net_share=near,mean_shot_distance=30)
def test_target_and_future_game_never_enter_rolling():
 d=rolling([row('2024-01-01'),row('2024-01-03',.9),row('2024-01-05',.8)])
 assert d.iloc[1].near_net_share_5==.2
 assert d.iloc[0].source_max_date is None
 assert all(r.source_max_date<r.date for r in d.iloc[1:].itertuples())
def test_same_day_is_embargoed():
 d=rolling([row('2024-01-01'),row('2024-01-01',.9)])
 assert d.prior_games.eq(0).all()
def test_invalid_team_orientation_rejected():
 with pytest.raises(ValueError,match='Duplicate team'):normalize({'gameState':'OFF','homeTeam':{'id':1},'awayTeam':{'id':1}})
def test_unknown_history_remains_missing():
 assert rolling([row('2024-01-01')]).shot_distance_5.isna().all()

def test_missing_special_team_situations_not_zero():
 game=dict(gameState='OFF',id=1,season=20242025,gameDate='2024-01-01',homeTeam={'id':1},awayTeam={'id':2},plays=[dict(typeDescKey='missed-shot',periodDescriptor={'periodType':'REG'},details={'eventOwnerTeamId':1})])
 rows,_,_=normalize(game)
 assert rows[0]['pp_attempts'] is None and rows[0]['pk_attempts'] is None

def game_fixture(side='right',code='1551'):
 return dict(id=1,gameState='OFF',season=20242025,gameDate='2024-01-01',homeTeam={'id':1},awayTeam={'id':2},plays=[dict(typeDescKey='missed-shot',homeTeamDefendingSide=side,situationCode=code,periodDescriptor={'periodType':'REG'},details={'eventOwnerTeamId':1,'xCoord':89,'yCoord':0})])
def test_own_zone_shot_not_near_attacking_net():
 rows,_,_=normalize(game_fixture())
 assert rows[0]['mean_shot_distance']==178 and rows[0]['near_net_share']==0
 rows,_,_=normalize(game_fixture(side='left'))
 assert rows[0]['mean_shot_distance']==0

def test_unknown_net_orientation_remains_missing():
 rows,_,_=normalize(game_fixture(side=None))
 assert rows[0]['mean_shot_distance'] is None and rows[0]['orientation_missing_attempts']==1

def test_empty_net_six_on_five_is_not_powerplay():
 rows,_,_=normalize(game_fixture(code='1560'))
 assert rows[0]['pp_attempts'] is None and rows[0]['unknown_situation_attempts']==1

def test_partial_game_and_wrong_game_id_rejected():
 g=game_fixture();g['gameState']='LIVE'
 with pytest.raises(ValueError,match='Incomplete'):normalize(g)
 with pytest.raises(ValueError,match='Game identity'):normalize(game_fixture(),expected_game_id=2)

def test_duplicate_roster_rejected():
 g=game_fixture();g['rosterSpots']=[dict(playerId=4,teamId=1,positionCode='G')]*2
 with pytest.raises(ValueError,match='Duplicate roster'):normalize(g)

def test_partial_schedule_gap_is_not_rest_and_season_resets():
 r1=dict(row('2024-01-01'),season='20232024');r2=dict(row('2024-01-05'),season='20232024');r3=dict(row('2024-10-01'),season='20242025')
 d=rolling([r1,r2,r3])
 assert d.iloc[1].observed_gap_days==3 and d.rest_days.isna().all()
 assert d.iloc[2].prior_games==0
 complete=rolling([r1,r2],{(55,'20232024')})
 assert complete.iloc[1].rest_days==3
