from pathlib import Path
from unittest.mock import patch
import copy
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
import overview_ui as ov
NOW=pd.Timestamp.now(tz='UTC')
def fixture(now=NOW):
 created=(now-pd.Timedelta(days=2)).isoformat();past=(now-pd.Timedelta(days=1)).isoformat();future=(now+pd.Timedelta(hours=1)).isoformat()
 nfl=dict(game_id='nfl1',home_team='DET',away_team='CHI',v4_pick='DET',v4_adjusted_confidence=.6,captured_at_utc=created,settlement_status='final',actual_home_score=24,actual_away_score=10)
 cfb=dict(game_id='cfb1',home_team='Troy',away_team='Southern Mississippi',home_win_prob=.7,predicted_winner='Troy',snapshot_created_utc=created,kickoff_utc=past,schedule_kickoff_utc=past,correct=1,actual_winner='Troy')
 nhl=[dict(game_id='nhl1',home_team='TOR',away_team='NSH',candidate=k,home_win_prob=.6,created_at_utc=created,start_time_utc=future,status='pending',actual_home_win=None,bundle_sha256=ov.FROZEN_NHL) for k in ('reference_control','decay2_logistic','linear_regulation_blend')]
 data={'nfl':[nfl,{**nfl,'captured_at_utc':past,'v4_adjusted_confidence':.9}],'cfb':[cfb],'shadow':[],'nhl':nhl,'goalie':[], 'nba':dict(feed_status='enabled',bundle_sha256=ov.FROZEN_NBA,updated_at_utc=created,predictions=[]),'nfl_update':dict(captured_at_utc=created),'cfb_update':dict(generated_at_utc=created),'shadow_update':{},'nhl_update':dict(as_of_utc=created),'goalie_update':dict(as_of_utc=created)}
 return {k:dict(ok=True,data=v) for k,v in data.items()}

def navigate_report(app,page):
 app.button(key='bp_open_menu').click().run()
 app.button(key='bp_drawer_'+page.lower().replace(' ','_')).click().run()
 return app

def test_repeated_nfl_updates_and_parallel_nhl_models_do_not_inflate_primary_record():
 board,available,updates=ov.prepare(fixture(),NOW);assert len(board[board.group=='nfl'])==1
 assert ov.metrics(board[board.group=='nfl'])['wins']==1
 assert board[board.group=='nfl'].iloc[0].p==.6
 primary=board[board.apply(lambda r:ov.PRIMARY[r.sport]==r.group,axis=1)];assert len(primary)==3 and ov.metrics(primary)['games']==2

def test_weekly_original_latest_ties_and_late_snapshots():
 data=fixture();base=data['nfl']['data'][0]
 first={**base,'game_id':'2026_05_CHI_DET','v4_pick':'CHI'}
 last={**first,'v4_pick':'DET','captured_at_utc':(NOW-pd.Timedelta(hours=2)).isoformat()}
 late={**first,'captured_at_utc':NOW.isoformat()}
 tie={**base,'game_id':'2026_05_NYG_WAS','actual_home_score':27,'actual_away_score':27,'settlement_status':'tie'}
 data['nfl']['data']=[first,last,late,tie]
 with patch('overview_ui.context',return_value={'start_time_utc':(NOW-pd.Timedelta(hours=1)).isoformat()}):
  original,ok=ov.weekly_board(data,'NFL',NOW)
  latest,_=ov.weekly_board(data,'NFL',NOW,True)
 assert ok and ov.weekly_metrics(original)['losses']==1
 assert ov.weekly_metrics(latest)['wins']==1
 assert ov.weekly_metrics(latest)['ties']==1 and ov.weekly_metrics(latest)['pending']==0
 assert set(latest.period)=={'2026 · Week 5'}
 assert 'Tie · excluded' in ov.weekly_game_table(latest).Result.values

def test_weekly_results_open_from_overview_results():
 with patch('overview_ui.load_overview',return_value=fixture()), patch('game_center_ui.load_scores',return_value={}):
  at=AppTest.from_file(Path(__file__).resolve().parents[1]/'app.py',default_timeout=20).run()
  assert not any(b.label=='Refresh' or b.key=='bp_menu_weekly' for b in at.button)
  assert not any('Feeds verified' in m.value for m in at.markdown)
  navigate_report(at,'Results')
  at.radio(key='overview_results_period').set_value('Weekly').run()
  assert not at.exception and any(t.value=='Weekly results' for t in at.title)
  assert any(m.label=='Record' for m in at.metric)

def test_late_snapshots_and_future_settlements_excluded():
 data=fixture()['nhl']['data'];late=copy.deepcopy(data[0]);late['created_at_utc']=late['start_time_utc'];assert ov.normalize('nhl',[late],NOW)==[]
 future=copy.deepcopy(data[0]);future.update(status='settled',actual_home_win=1);assert ov.normalize('nhl',[future],NOW)==[]

def test_nba_wrong_model_and_legacy_shadow_not_accepted():
 with pytest.raises(ValueError):ov.normalize('nba',dict(feed_status='enabled',bundle_sha256='wrong',predictions=[]),NOW)
 r=fixture()['cfb']['data'][0];r.update(settled=False,bundle_sha256=ov.FROZEN_SHADOW,bundle_frozen_at_utc=NOW.isoformat());assert ov.normalize('shadow',[r],NOW)==[]


def test_metrics_use_saved_probability_and_confidence_not_pending_outcomes():
 board,_,_=ov.prepare(fixture(),NOW);m=ov.metrics(board[board.group=='cfb']);assert m['games']==1 and m['brier']==pytest.approx(.09)
 assert ov.metrics(board[board.group=='reference_control'])['accuracy'] is None

def test_unavailable_sport_remains_unknown_and_navigation_works():
 data=fixture();data['cfb']={'ok':False,'data':None}
 with patch('overview_ui.load_overview',return_value=data):
  at=AppTest.from_file(Path(__file__).resolve().parents[1]/'app.py',default_timeout=15).run();assert not at.exception
  assert at.radio(key='bp_sport').value=='CFB'
  navigate_report(at,'Season records')
  assert any('unavailable for CFB' in w.value for w in at.warning)
  assert any('Official prospective record' in m.value and 'Feed unavailable' in m.value for m in at.markdown)
  assert not any('historical test' in m.value.lower() for m in at.markdown)
  at.button(key='open_NFL').click().run();assert at.radio(key='bp_sport').value=='NFL' and not at.exception

def test_tonight_uses_verified_cfb_schedule_instead_of_original_placeholder():
 data=fixture();r=data['cfb']['data'][0];r.update(correct=None,actual_winner=None,kickoff_utc=(NOW-pd.Timedelta(days=1)).isoformat(),schedule_kickoff_utc=(NOW+pd.Timedelta(hours=1)).isoformat())
 board,_,_=ov.prepare(data,NOW);assert board[board.group=='cfb'].iloc[0].start==NOW+pd.Timedelta(hours=1)

def test_game_center_separates_today_results_and_pending_at_central_midnight():
    now=pd.Timestamp('2026-10-07T04:30:00Z')
    rows=[ov.row('a','NHL','reference_control','SEA','VGK',.92,now-pd.Timedelta(days=1),now-pd.Timedelta(hours=2),True,0),ov.row('b','CFB','cfb','Troy','SM',.7,now-pd.Timedelta(days=1),now-pd.Timedelta(minutes=5)),ov.row('c','NHL','reference_control','DET','OTT',.6,now-pd.Timedelta(days=1),now+pd.Timedelta(hours=2))]
    board=pd.DataFrame(rows);board['confidence']=board.p.where(board.p.ge(.5),1-board.p)
    assert list(ov.select_games(board,'Today','All sports','',now).game_id)==['a','b']
    assert list(ov.select_games(board,'Results','All sports','',now).game_id)==['a']
    assert list(ov.select_games(board,'Awaiting finals','All sports','',now).game_id)==['b']
    assert list(ov.select_games(board,'Upcoming','NHL','det',now).game_id)==['c']
    html=ov.game_cards(board,now)
    assert 'desk-state loss' in html and 'Final winner: VGK' in html
    assert 'Status unavailable' in html and 'Result pending · excluded from record' in html

def test_game_cards_escape_teams_and_show_audit_without_changing_probability():
    now=pd.Timestamp('2026-10-07T14:00:00Z')
    r=ov.row('2026020051','NHL','reference_control','SEA','<script>',.923646349229591,now-pd.Timedelta(days=1),now-pd.Timedelta(hours=12),True,0)
    board=pd.DataFrame([r]);board['confidence']=board.p
    html=ov.game_cards(board,now)
    assert '&lt;script&gt;' in html and '<script>' not in html
    assert '92.4%' not in html and 'Confidence unavailable' in html and 'missing power-play feature' in html and 'desk-state loss' in html
    assert board.iloc[0].p==.923646349229591


def test_yesterday_recap_central_date_original_picks_ties_and_parallel_models():
 now=pd.Timestamp('2026-10-16T06:00:00Z');data=fixture();capture='2026-10-14T12:00:00Z';start='2026-10-16T02:00:00Z'
 base=data['nfl']['data'][0]
 first={**base,'captured_at_utc':capture,'v4_pick':'CHI'}
 later={**first,'captured_at_utc':'2026-10-15T12:00:00Z','v4_pick':'DET'}
 tie={**first,'game_id':'tie','settlement_status':'tie','actual_home_score':17,'actual_away_score':17}
 data['nfl']['data']=[first,later,tie]
 data['cfb']['data'][0].update(snapshot_created_utc=capture,kickoff_utc=start,schedule_kickoff_utc=start,correct=None,actual_winner=None)
 for r in data['nhl']['data']:r.update(created_at_utc=capture,start_time_utc=start,status='settled',actual_home_win=1)
 before=copy.deepcopy(data)
 with patch('overview_ui.context',return_value={'start_time_utc':start}):
  day,shown,_=ov.yesterday_recap(data,now)
 assert str(day)=='2026-10-15' and len(shown)==4
 m=ov.weekly_metrics(shown)
 assert (m['wins'],m['losses'],m['ties'],m['pending'])==(1,1,1,1)
 assert data==before
 with patch('overview_ui.context',return_value=None):
  _,empty,available=ov.yesterday_recap({},now)
 assert empty.empty and not any(available.values())


def test_football_cards_distinguish_forecast_refresh_and_results_check():
    now = pd.Timestamp('2026-11-08T12:50:00Z')
    data = fixture(now)
    forecast = '2026-11-07T18:07:00Z'
    data['nfl_update']['data']['captured_at_utc'] = forecast
    data['cfb_update']['data']['generated_at_utc'] = forecast
    data['nfl_results'] = dict(ok=True, data=dict(sport='nfl', status='success', checked_at_utc='2026-11-08T12:48:00Z'))
    data['cfb_results'] = dict(ok=True, data=dict(sport='cfb', status='success', checked_at_utc='2026-11-08T12:49:00Z'))
    with patch('overview_ui.load_overview', return_value=data), patch('game_center_ui.load_scores', return_value={}):
        app = AppTest.from_string(f'import overview_ui as ov\nov.render_overview("{now.isoformat()}")').run()
    assert not app.exception
    for sport, checked in [('NFL', 'Nov 8 · 6:48 AM CT'), ('CFB', 'Nov 8 · 6:49 AM CT')]:
        card = next(m.value for m in app.markdown if f'<div class="ov-name">{sport}</div>' in m.value)
        assert '<span>Forecast refreshed</span><span>Nov 7 · 12:07 PM CT</span>' in card
        assert f'<span>Results checked</span><span>{checked}</span>' in card


def test_live_record_card_counts_only_confirmed_finals_awaiting_grading():
    data = fixture()
    now = pd.Timestamp('2026-11-08T13:00:00Z')
    base = dict(data['cfb']['data'][0], snapshot_created_utc='2026-11-07T06:00:00Z')
    data['cfb']['data'] = [
        dict(base, game_id='graded', schedule_kickoff_utc='2026-11-07T20:00:00Z'),
        dict(base, game_id='future', schedule_kickoff_utc='2026-11-14T18:00:00Z', correct=None),
        dict(base, game_id='live', schedule_kickoff_utc='2026-11-08T12:00:00Z', correct=None),
        dict(base, game_id='final', schedule_kickoff_utc='2026-11-08T09:00:00Z', correct=None),
    ]
    final = dict(start_time_utc='2026-11-08T09:00:00Z', state='final')
    with patch('overview_ui.load_overview', return_value=data), patch('game_center_ui.load_scores', return_value={}), patch(
        'overview_ui.context', side_effect=lambda sport, gid, home, away, feed=None: final if gid == 'final' else None
    ):
        app = AppTest.from_string(f'import overview_ui as ov\nov.render_overview("{now.isoformat()}")').run()
    assert not app.exception
    card = next(m.value for m in app.markdown if '<div class="ov-name">CFB</div>' in m.value)
    assert '<b>1</b><span>Upcoming</span>' in card
    assert '<span>Awaiting grading</span><span>1</span>' in card


def test_overview_renders_with_empty_forecast_feeds():
    with patch('overview_ui.load_overview', return_value={}), patch('game_center_ui.load_scores', return_value={}):
        app = AppTest.from_string('import overview_ui as ov\nov.render_overview("2026-11-11T03:40:00Z")').run()
    assert not app.exception
    assert any('Feed unavailable' in m.value for m in app.markdown)


def test_recent_forecast_check_with_old_snapshots_is_healthy_without_changing_record():
    from tests.test_cbb_overview import feed
    now=pd.Timestamp.now(tz='UTC')
    data=feed();data['updated_at_utc']=(now-pd.Timedelta(minutes=10)).isoformat()
    data['predictions'][0].update(status='settled',actual_home_win=1,start_time_utc=(now-pd.Timedelta(hours=1)).isoformat())
    payload={'cbb':dict(ok=True,data=data),'cbb_results':dict(ok=True,data=dict(sport='cbb',status='success',checked_at_utc=now.isoformat()))}
    before=copy.deepcopy(payload)
    with patch('overview_ui.load_overview',return_value=payload),patch('game_center_ui.load_scores',return_value={}):
        app=AppTest.from_string(f'import overview_ui as ov\nov.render_overview("{now.isoformat()}")').run()
    assert not app.exception
    card=next(m.value for m in app.markdown if '<div class="ov-name">CBB</div>' in m.value)
    assert 'Latest saved forecast' in card and 'Forecasts checked' in card and 'Feed verified' in card
    assert 'overdue' not in card.lower() and '1–0' in card
    assert payload==before
    data['updated_at_utc']=(now-pd.Timedelta(days=2)).isoformat()
    assert ov.forecast_health('CBB',payload,now)[1:] == ('Forecast checks overdue','warning')
    data['capture_blocked_reason']='missing_stats'
    assert ov.forecast_health('CBB',payload,now)[1:] == ('Forecast capture blocked','warning')
    data['capture_blocked_reason']=None;data['updated_at_utc']=(now+pd.Timedelta(hours=1)).isoformat()
    assert ov.forecast_health('CBB',payload,now)[2]=='unknown'
    del data['updated_at_utc']
    assert ov.forecast_health('CBB',payload,now)[2]=='unknown'
