import json
import pytest
from pipeline.refresh_prediction_registry import official_schedule, reconcile, refresh

NOW='2026-12-20T18:00:00Z'
START='2026-12-20T20:00:00Z'


def event():
    return dict(id='1',season={'type':2},competitions=[dict(date=START,status={'type':{'state':'pre'}},competitors=[
        dict(homeAway='home',team={'id':'10','abbreviation':'DET','location':'Detroit','displayName':'Detroit'}),
        dict(homeAway='away',team={'id':'11','abbreviation':'CHI','location':'Chicago','displayName':'Chicago'})])])


def row():
    return dict(game_id='saved-nfl',home_team='DET',away_team='CHI',kickoff_utc=START,
        captured_at_utc='2026-12-20T17:00:00Z',v4_pick='DET',v4_adjusted_confidence='.6')


def test_verified_schedule_mapping_and_pregame_observation():
    schedule=official_schedule('NFL',NOW,lambda u:json.dumps({'events':[event()]}).encode())
    assert len(schedule)==1
    picks, observations=reconcile('NFL',schedule,[row()],{'uri':'source','sha256':'hash'},NOW)
    assert picks[0]['game_id']=='saved-nfl'
    assert observations[0]['snapshot']['predicted_winner']=='10'


def test_ambiguous_matches_and_late_observations_fail_safely():
    schedule=official_schedule('NFL',NOW,lambda u:json.dumps({'events':[event()]}).encode())
    assert reconcile('NFL',schedule,[row(),dict(row(),game_id='other-local-id')],{'uri':'source'},NOW)==([],[])
    assert 'Multiple' in schedule[0]['blocked_reason']
    schedule=official_schedule('NFL',NOW,lambda u:json.dumps({'events':[event()]}).encode())
    picks, observations=reconcile('NFL',schedule,[row()],{'uri':'source'},START)
    assert picks and not observations


def test_nfl_missing_start_never_guessed():
    schedule=official_schedule('NFL',NOW,lambda u:json.dumps({'events':[event()]}).encode())
    saved=row();saved.pop('kickoff_utc')
    assert reconcile('NFL',schedule,[saved],{'uri':'source'},NOW)==([],[])


def test_failure_health_persisted_once(tmp_path):
    def unavailable(url): raise TimeoutError('source unavailable')
    with pytest.raises(RuntimeError): refresh(tmp_path,NOW,unavailable)
    files=list(tmp_path.rglob('health.json'))
    assert len(files)==5
    before={str(p):p.stat().st_mtime_ns for p in files}
    with pytest.raises(RuntimeError): refresh(tmp_path,NOW,unavailable)
    assert before=={str(p):p.stat().st_mtime_ns for p in files}


def test_crossdivision_scope_is_not_assumed_from_scoreboard_group():
    payload=event()
    games=official_schedule('CFB',NOW,lambda u:json.dumps({'events':[payload]}).encode())
    assert games[0]['supported'] is None
    payload['season']['type']=3
    games=official_schedule('CFB',NOW,lambda u:json.dumps({'events':[payload]}).encode())
    assert games[0]['supported'] is False


def test_missing_or_truncated_event_response_fails():
    with pytest.raises(ValueError):
        official_schedule('NFL',NOW,lambda u:b'{}')
    with pytest.raises(ValueError):
        official_schedule('NFL',NOW,lambda u:json.dumps({'events':[event()]*1000}).encode())


def test_live_state_prevents_revision_even_if_scheduled_time_future():
    schedule=official_schedule('NFL',NOW,lambda u:json.dumps({'events':[event()]}).encode())
    schedule[0]['status']='live'
    picks,observations=reconcile('NFL',schedule,[row()],{'uri':'source'},NOW)
    assert picks and not observations


def test_cbb_scope_requires_independent_ordered_canonical_pair():
    import io
    import pandas as pd
    from pipeline.refresh_prediction_registry import verify_cbb_scope
    raw=io.BytesIO()
    pd.DataFrame([dict(game_id=1, home_id=10, away_id=11, date=START, home_conference_id=2,away_conference_id=3)]).to_parquet(raw)
    game=dict(sport='CBB',provider_event_id='1',home_id='10',away_id='11',start_time=START,season_type=2,supported=None)
    assert verify_cbb_scope([game],NOW,lambda u:raw.getvalue())[0]['supported'] is True
    game=dict(game,home_id='11',away_id='10',supported=None)
    assert verify_cbb_scope([game],NOW,lambda u:raw.getvalue())[0]['supported'] is None


def test_original_ledger_import_is_explicitly_reconstructed_before_latest():
    schedule=official_schedule('NFL',NOW,lambda u:json.dumps({'events':[event()]}).encode())
    latest=dict(row(),captured_at_utc='2026-12-20T17:30:00Z',v4_adjusted_confidence='.7',_original=row())
    picks,observations=reconcile('NFL',schedule,[latest],{'uri':'original-ledger'},NOW)
    assert len(observations)==2
    assert observations[0]['reconstructed'] is True
    assert observations[0]['snapshot']['raw_probability']==.6
    assert observations[1]['snapshot']['raw_probability']==.7
    assert not observations[1].get('reconstructed',False)


def test_current_qb_review_prevents_accepting_an_old_clean_refresh():
    import csv,io
    from pipeline.refresh_prediction_registry import saved_feed
    original=row();out=io.StringIO();writer=csv.DictWriter(out,fieldnames=list(original));writer.writeheader();writer.writerow(original)
    latest=dict(original,bundle_version='BP_V4_2026_FROZEN_20261005',qb_input_review_required=False,
                availability_checked_at_utc='2026-12-20T17:00:00Z',captured_at_utc='2026-12-20T17:30:00Z')
    availability={'games':{'saved-nfl':dict(qb_review_required=True,latest_forecast=latest,
        home={'team':'DET'},away={'team':'CHI'},kickoff_utc=START)}}
    rows,source=saved_feed('NFL',lambda url:out.getvalue().encode() if url.endswith('.csv') else json.dumps(availability).encode())
    assert rows[0]['captured_at_utc']==original['captured_at_utc']
    schedule=official_schedule('NFL',NOW,lambda url:json.dumps({'events':[event()]}).encode())
    picks,observations=reconcile('NFL',schedule,rows,source,NOW)
    assert not observations and picks[0]['validation_status']=='under_review'
    assert 'quarterback' in schedule[0]['blocked_reason']


def test_repeated_nfl_snapshots_select_original_and_preserve_latest_overlay():
    import copy
    schedule=official_schedule('NFL',NOW,lambda u:json.dumps({'events':[event()]}).encode())
    first=row()
    later=dict(first,captured_at_utc='2026-12-20T17:10:00Z',v4_adjusted_confidence='.65')
    latest=dict(first,captured_at_utc='2026-12-20T17:30:00Z',v4_adjusted_confidence='.7')
    rows=[dict(latest,_original=later),dict(latest,_original=first)]
    preserved=copy.deepcopy(rows)
    picks,observations=reconcile('NFL',schedule,rows,{'uri':'source'},NOW)
    assert len(picks)==1 and picks[0]['raw_probability']==.7
    assert observations[0]['reconstructed'] is True
    assert observations[0]['snapshot']['raw_probability']==.6
    assert observations[0]['snapshot']['prediction_timestamp']==first['captured_at_utc']
    assert observations[1]['snapshot']['raw_probability']==.7
    assert rows==preserved


def test_repeated_nfl_raw_rows_keep_earliest_without_inventing_latest():
    schedule=official_schedule('NFL',NOW,lambda u:json.dumps({'events':[event()]}).encode())
    later=dict(row(),captured_at_utc='2026-12-20T17:30:00Z',v4_adjusted_confidence='.8')
    picks,observations=reconcile('NFL',schedule,[later,row(),row()],{'uri':'source'},NOW)
    assert len(picks)==1 and picks[0]['raw_probability']==.6
    assert len(observations)==1


@pytest.mark.parametrize('changes',[dict(home_team='CHI',away_team='DET'),dict(away_team='GB'),
    dict(model_version='unknown'),dict(bundle_version='future-model'),dict(home_id='999')])
def test_conflicting_nfl_snapshots_are_not_hidden_by_deduplication(changes):
    schedule=official_schedule('NFL',NOW,lambda u:json.dumps({'events':[event()]}).encode())
    conflicting=dict(row(),captured_at_utc='2026-12-20T17:30:00Z',**changes)
    picks,observations=reconcile('NFL',schedule,[row(),conflicting],{'uri':'source'},NOW)
    assert not picks and not observations
    assert 'Conflicting' in schedule[0]['blocked_reason']
