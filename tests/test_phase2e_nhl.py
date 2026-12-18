"""Deterministic scope/accounting fixtures; no NHL network or qualification forecasts."""
from copy import deepcopy
from datetime import datetime,timedelta,timezone
import hashlib,json
import pytest
from research.phase2e_20261217.nhl_scope import choose_scope,wilson,team_history_matrix,assess_game
from research.phase2d_20261217 import nhl_compatible as model


def game(gid=1,start='2030-01-02T00:00:00Z',home=6,away=19,state='FUT'):
 return {'id':gid,'season':20262027,'gameType':2,'gameState':state,'gameScheduleState':'OK','neutralSite':False,'startTimeUTC':start,'homeTeam':{'id':home,'score':2,'abbrev':'BOS'},'awayTeam':{'id':away,'score':1,'abbrev':'STL'}}

def snapshot(games,begin='2030-01-01',end='2030-01-03'):
 a=datetime.fromisoformat(begin);b=datetime.fromisoformat(end)
 return {'games':games,'official_season_start':begin,'calendar_dates':[(a+timedelta(days=i)).date().isoformat() for i in range((b-a).days+1)]}

def test_scope_is_predeclared_by_time_not_team_or_success():
 games=[game(1,'2030-01-01T01:00:00Z'),game(2,'2030-01-01T01:00:01Z',home=68),game(3,'2030-01-02T00:00:00Z'),game(4,'2030-01-02T00:00:01Z')]
 games[2]['gameScheduleState']='PPD'
 selected=choose_scope({'games':games},'2030-01-01T00:00:00Z')
 assert [g['id'] for g in selected]==[2,3] # Lower exclusive; upper inclusive; postponement retained.
 assert selected[0]['homeTeam']['id']==68

def test_duplicate_event_cannot_inflate_denominator():
 g=game()
 with pytest.raises(ValueError,match='duplicate'):choose_scope({'games':[g,deepcopy(g)]},'2030-01-01T00:00:00Z')

def test_wilson_zero_success_is_not_proof_of_high_availability():
 low,high=wilson(0,4);assert low==0 and .48<high<.50
 assert wilson(0,0) is None
 with pytest.raises(ValueError):wilson(5,4)

def test_all32_history_cache_holes_stay_explicit():
 games=[game(i+1,f'2030-01-{i+1:02d}T00:00:00Z',state='OFF') for i in range(8)]
 rows=team_history_matrix(snapshot(games,begin='2030-01-01',end='2030-01-10'),{3:{},4:{},5:{}},'2030-01-10')
 assert len(rows)==32 and {r['provider_team_id'] for r in rows}==model.CURRENT_PROVIDER_IDS
 r=next(r for r in rows if r['provider_team_id']==6)
 assert r['required_prior_game_ids']==[4,5,6,7,8] and r['available_cached_games']==2
 assert not r['complete_five_game_cache'] and r['missing_cached_game_ids']==[6,7,8]


def test_entire_previous_utc_date_excluded_from_statistics():
 games=[game(i+1,f'2030-01-{i+1:02d}T23:00:00Z',state='OFF') for i in range(9)]
 rows=team_history_matrix(snapshot(games,begin='2030-01-01',end='2030-01-10'),{},'2030-01-10')
 r=next(r for r in rows if r['provider_team_id']==6)
 assert 9 not in r['required_prior_game_ids'] and r['required_prior_game_ids']==[4,5,6,7,8]


def test_expired_target_remains_a_blocked_record_not_an_exclusion():
 g=game();out=assess_game(snapshot([g]),{},[],g,'2030-01-02T00:00:01Z')
 assert out['game_id']==g['id'] and not out['inference_feasible']
 assert any(x['code']=='invalid_target_or_cutoff' for x in out['blocked_reasons'])
 assert out['raw_home_probability'] is None and out['actual_prediction_created_at'] is None


def test_missing_prior_events_do_not_create_zero_quality_or_a_forecast():
 past=[game(i+1,f'2030-01-{i+1:02d}T00:00:00Z',state='OFF') for i in range(8)]
 g=game(20,'2030-01-10T00:00:00Z');out=assess_game(snapshot(past+[g],end='2030-01-10'),{},[],g,'2030-01-09T20:00:00Z')
 assert out['required_prior_games']==5 and out['available_prior_games']==0
 assert out['required_event_observations'] is None
 assert any(x['code']=='required_pbp_missing' for x in out['blocked_reasons'])
 assert not out['inference_feasible'] and out['control_home_probability'] is None


def test_current_utah_is_verified_without_historical_id_alias():
 g=game(home=68);assert model.ordered_ids(g)==(68,19)
 g['homeTeam']['id']=59
 out=assess_game(snapshot([g]),{},[],g,'2030-01-01T20:00:00Z')
 assert not out['inference_feasible'] and any(x['code']=='invalid_target_or_cutoff' for x in out['blocked_reasons'])


def test_stale_receipt_and_missing_source_hash_are_explicit(tmp_path):
 p=tmp_path/'body.json';p.write_text('{}');r={'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'first_observed_time':'2029-12-29T00:00:00Z','acquisition_time':'2029-12-29T00:00:00Z','publication_time':None}
 g=game();out=assess_game(snapshot([g]),{},[r],g,'2030-01-01T20:00:00Z')
 assert any(x['code']=='source_receipt_or_freshness' and 'stale' in x['reason'] for x in out['blocked_reasons'])
 r['sha256']='a'*64
 out=assess_game(snapshot([g]),{},[r],g,'2030-01-01T20:00:00Z')
 assert any('hash mismatch' in x['reason'] for x in out['blocked_reasons'])


def test_postponement_and_unknown_opponent_are_not_forced_predictions():
 g=game();g['gameScheduleState']='PPD';out=assess_game(snapshot([g]),{},[],g,'2030-01-01T20:00:00Z')
 assert any('postponed' in x['reason'] for x in out['blocked_reasons'])
 g=game(away=999);out=assess_game(snapshot([g]),{},[],g,'2030-01-01T20:00:00Z')
 assert not out['inference_feasible'] and out['raw_home_probability'] is None
