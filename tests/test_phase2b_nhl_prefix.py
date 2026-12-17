from research.phase2b_20261216.nhl.prefix_features import extract,build
import pytest

def fixture():
 g=dict(id=1,gameState='OFF',gameType=2,season=20242025,startTimeUTC='2024-10-04T18:00:00Z',gameDate='2024-10-04',homeTeam={'id':1},awayTeam={'id':2},plays=[])
 return g,dict(id=1,startTimeUTC=g['startTimeUTC'],homeTeam={'id':1},awayTeam={'id':2})
def test_no_target_beyond_prefix():
 g,e=fixture();g['startTimeUTC']='2025-01-01T00:00:00Z';e['startTimeUTC']=g['startTimeUTC']
 with pytest.raises(ValueError,match='prefix'):extract(g,e)
def test_schedule_orientation_fail_closed():
 g,e=fixture();e['homeTeam']['id']=2
 with pytest.raises(ValueError,match='orientation'):extract(g,e)
def test_incomplete_prefix_not_complete_rest():
 g,e=fixture();rows,_,_=extract(g,e);missing=dict(e,id=2)
 f=build(rows,[e,missing]);assert not f.complete_schedule_history.any() and f.rest_days.isna().all()
def test_completed_prefix_first_history_is_missing():
 g,e=fixture();rows,_,_=extract(g,e);f=build(rows,[e]);assert f.complete_schedule_history.all() and f.shot_distance_5.isna().all()

def test_duplicate_team_game_not_double_counted():
 g,e=fixture();rows,_,_=extract(g,e)
 with pytest.raises(ValueError,match='Duplicate'):build(rows+rows,[e])

def test_invalid_geometry_missing_without_editing_raw():
 g,e=fixture();g['plays']=[dict(typeDescKey='missed-shot',periodDescriptor={'periodType':'REG'},homeTeamDefendingSide='left',situationCode='1551',details={'eventOwnerTeamId':1,'xCoord':1001,'yCoord':0})]
 rows,_,q=extract(g,e)
 assert q['invalid_coordinates']==1 and rows[0]['mean_shot_distance'] is None
 assert g['plays'][0]['details']['xCoord']==1001
