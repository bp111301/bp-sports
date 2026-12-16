import copy
import pytest
from prediction_history import accept_prediction, read_events, project_history, record_result
from prediction_coverage import build_registry, adapt_score_feed
from pipeline.build_prediction_registry import build

START = '2026-12-20T20:00:00Z'
NOW = '2026-12-20T19:00:00Z'


def pick():
    return dict(sport='NFL', game_id='g', model_id='v4', model_version='sha', home_id='a', away_id='b',
        predicted_winner='a', prediction_timestamp='2026-12-20T18:00:00Z', raw_probability=.6,
        source={'uri': 'https://source/event/g'}, revision_reason='New inputs', validation_status='valid')


def test_history_restart_duplicate_and_closing(tmp_path):
    path = tmp_path / 'history.jsonl'
    first, changed = accept_prediction(path, pick(), observed_at=NOW, actual_start=START)
    assert changed
    assert not accept_prediction(path, pick(), observed_at=NOW, actual_start=START)[1]
    second = dict(pick(), raw_probability=.7, prediction_timestamp=NOW)
    accept_prediction(path, second, observed_at=NOW, actual_start=START)
    projection = project_history(read_events(path), sport='NFL', game_id='g', model_id='v4', model_version='sha', now=START)
    assert projection['original'] == first
    assert projection['closing']['raw_probability'] == .7
    assert len(projection['revisions']) == 1


@pytest.mark.parametrize('changes', [dict(home_id='b', away_id='a'), dict(raw_probability=float('nan')), dict(validation_status='failed'), dict(source={})])
def test_invalid_revisions(tmp_path, changes):
    path = tmp_path / 'history.jsonl'
    accept_prediction(path, pick(), observed_at=NOW, actual_start=START)
    with pytest.raises(ValueError):
        accept_prediction(path, dict(pick(), **changes), observed_at=NOW, actual_start=START)


def test_lock_and_reconstruction(tmp_path):
    path = tmp_path / 'history.jsonl'
    with pytest.raises(ValueError):
        accept_prediction(path, pick(), observed_at=START, actual_start=START)
    accept_prediction(path, pick(), observed_at=START, actual_start=START, reconstructed=True)
    projected = project_history(read_events(path), sport='NFL', game_id='g', model_id='v4', model_version='sha', now=START)
    assert projected['closing'] is None


def test_result_wrong_opponents(tmp_path):
    path = tmp_path / 'history.jsonl'
    accept_prediction(path, pick(), observed_at=NOW, actual_start=START)
    with pytest.raises(ValueError):
        record_result(path, sport='NFL', game_id='g', model_id='v4', model_version='sha', result_id='r', winning_team_id='other', source='source', verified_at=START, grade='won')


def test_all_sports_coverage_and_noop(tmp_path):
    games = [dict(sport=s, game_id=s, home_id='a', away_id='b', identity_status='verified', supported=True,
                  start_time=START, status='scheduled') for s in ('NFL','CFB','NBA','NHL','CBB')]
    games[1]['season_type'] = 'postseason'
    games[2]['status'] = 'cancelled'
    payload = dict(schedule=games, predictions=[])
    result = build(payload, tmp_path, NOW)
    assert [g['coverage_state'] for g in result['games']] == ['awaiting_required_data','unsupported','cancelled','awaiting_required_data','awaiting_required_data']
    before = {str(p): p.stat().st_mtime_ns for p in tmp_path.rglob('*.json')}
    for _ in range(100):
        build(payload, tmp_path, NOW)
    assert before == {str(p): p.stat().st_mtime_ns for p in tmp_path.rglob('*.json')}
    assert not (tmp_path / 'history.jsonl').exists()


def test_untrusted_score_labels_are_not_canonical():
    rows = adapt_score_feed({'games': [dict(sport='NFL', game_id='g', home_team='A', away_team='B', start_time_utc=START)]}, scope={})
    assert build_registry(rows, [], now=NOW)['games'][0]['coverage_state'] == 'identity_review'


def test_result_idempotent_and_correction_requires_review(tmp_path):
    path = tmp_path / 'history.jsonl'
    accept_prediction(path, pick(), observed_at=NOW, actual_start=START)
    args = dict(sport='NFL', game_id='g', model_id='v4', model_version='sha', result_id='r', winning_team_id='a', source='source', verified_at=START, grade='won')
    assert record_result(path, **args)[1]
    assert not record_result(path, **dict(args, verified_at='2026-12-21T20:00:00Z'))[1]
    with pytest.raises(ValueError):
        record_result(path, **dict(args, winning_team_id='b', grade='lost'))


def test_first_observation_clock_preserved_across_replays(tmp_path):
    path=tmp_path/'history.jsonl'
    first,_=accept_prediction(path,pick(),observed_at=NOW,actual_start=START)
    duplicate,changed=accept_prediction(path,pick(),observed_at='2026-12-20T19:30:00Z',actual_start=START)
    assert not changed
    assert duplicate==first
    assert duplicate['observed_at_utc']=='2026-12-20T19:00:00+00:00'
    assert read_events(path)==[first]


@pytest.mark.parametrize('retained_reconstructed',[False,True])
def test_reconstructed_original_replay_preserves_existing_event_and_source(tmp_path,retained_reconstructed):
    path=tmp_path/'history.jsonl'
    first,_=accept_prediction(path,pick(),observed_at=NOW,actual_start=START,reconstructed=retained_reconstructed)
    original_bytes=path.read_bytes()
    replay=dict(pick(),source={'uri':'https://other-receipt','sha256':'changed-grade-hash'},
                revision_reason='Reconstructed original ledger')
    event,changed=accept_prediction(path,replay,observed_at=START,actual_start=START,reconstructed=True)
    assert not changed and event==first
    assert path.read_bytes()==original_bytes
    projection=project_history(read_events(path),sport='NFL',game_id='g',model_id='v4',model_version='sha',now=START)
    assert projection['original']==first and projection['revisions']==[]


@pytest.mark.parametrize('changes',[dict(raw_probability=.7),dict(predicted_winner='b')])
def test_same_canonical_capture_conflicting_values_fail_without_history_write(tmp_path,changes):
    path=tmp_path/'history.jsonl'
    accept_prediction(path,pick(),observed_at=NOW,actual_start=START)
    original_bytes=path.read_bytes()
    with pytest.raises(ValueError,match='Conflicting forecast values'):
        accept_prediction(path,dict(pick(),**changes),observed_at=START,actual_start=START,reconstructed=True)
    assert path.read_bytes()==original_bytes


def test_same_probability_distinct_capture_is_a_real_revision(tmp_path):
    path=tmp_path/'history.jsonl'
    first,_=accept_prediction(path,pick(),observed_at=NOW,actual_start=START)
    second,changed=accept_prediction(path,dict(pick(),prediction_timestamp=NOW),observed_at=NOW,actual_start=START)
    assert changed and first['event_id']!=second['event_id']
    assert len(read_events(path))==2
