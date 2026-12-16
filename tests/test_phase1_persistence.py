import json
from pipeline.semantic_state import write_json_if_changed
from pipeline.result_corrections import build_correction, append_correction, project_scores


def test_100_polls_no_durable_writes(tmp_path):
    path=tmp_path/'health.json'
    assert write_json_if_changed(path,{'status':'success','checked_at_utc':'original','lifecycle':[]})
    original=path.read_bytes();mtime=path.stat().st_mtime_ns
    for i in range(100):
        assert not write_json_if_changed(path,{'status':'success','checked_at_utc':str(i),'lifecycle':[]})
    assert path.read_bytes()==original and path.stat().st_mtime_ns==mtime
    assert write_json_if_changed(path,{'status':'failed','checked_at_utc':'101','lifecycle':[]})


def test_result_once_nested_heartbeat_ignored(tmp_path):
    path=tmp_path/'state.json'
    state={'games':[{'id':'1','checked_at_utc':'a','state':'pending'}]}
    assert write_json_if_changed(path,state)
    state['games'][0].update(state='settled',checked_at_utc='b')
    assert write_json_if_changed(path,state)
    state['games'][0]['checked_at_utc']='c'
    assert not write_json_if_changed(path,state)


def test_score_correction_append_only_idempotent_projection(tmp_path):
    original={'sport':'NBA','game_id':'401910103','scores':{'23':110,'3':120}}
    official={**original,'scores':{'23':110,'3':122},'source':'official','source_sha256':'abc'}
    event=build_correction(original,official,'Official score correction','2026-12-15T00:00:00Z')
    path=tmp_path/'corrections.jsonl'
    assert append_correction(path,event)
    before=path.read_bytes()
    event['verified_at_utc']='2026-12-16T00:00:00Z'
    assert not append_correction(path,event)
    assert path.read_bytes()==before
    projected=project_scores(original,[event])
    assert projected['scores']['3']==122 and original['scores']['3']==120
    assert len(projected['correction_ids'])==1


def test_different_opponents_never_project():
    original={'sport':'CBB','game_id':'401920567','scores':{'2415':70,'119':80}}
    official={**original,'scores':{'2415':70,'2352':80},'source':'official','source_sha256':'abc'}
    event=build_correction(original,official,'Different official opponents')
    assert event['review_status']=='identity_review'
    assert project_scores(original,[event])['scores']==original['scores']


def test_official_identity_and_final_guard():
    import pytest
    from pipeline.result_corrections import official_observation
    payload={'header':{'id':'1','competitions':[{'status':{'type':{'name':'STATUS_FINAL','completed':True}},'competitors':[{'team':{'id':'a'},'score':'10'},{'team':{'id':'b'},'score':'12'}]}]}}
    url='https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event=1'
    assert official_observation(payload,'NBA','1',url)['scores']=={'a':10,'b':12}
    with pytest.raises(ValueError):official_observation(payload,'NBA','2',url)
    payload['header']['competitions'][0]['status']['type']['completed']=False
    with pytest.raises(ValueError):official_observation(payload,'NBA','1',url)


def test_checked_in_corrections_preserve_winners():
    from pathlib import Path
    rows=[json.loads(line) for line in Path('data/reliability/result_corrections.jsonl').read_text().splitlines()]
    assert len(rows)>=6 and len({r['correction_id'] for r in rows})==len(rows)
    audited={'401910103','401909694','401921808','401917962','401913528','401919213'}
    first={game:next(row for row in rows if row['game_id']==game) for game in audited}
    for row in first.values():
        assert row['review_status']=='source_verified'
        assert max(row['original_value'],key=row['original_value'].get)==max(row['corrected_value'],key=row['corrected_value'].get)


def test_confidence_health_transient_counts_do_not_rewrite(tmp_path):
    from pipeline.semantic_state import POLL_FIELDS
    ignored=POLL_FIELDS|{'as_of_utc','observed_at_utc','new_targets','new_paired_forecasts','new_settlements','restored_runtime_inputs'}
    path=tmp_path/'health.json'
    initial={'checked_at_utc':'a','sports':{'nhl':{'new_targets':1,'supported_future_games':2,'sources':[{'observed_at_utc':'a','sha256':'x'}]}},'errors':[]}
    assert write_json_if_changed(path,initial,ignored_fields=ignored)
    changed=json.loads(json.dumps(initial));changed['checked_at_utc']='b';changed['sports']['nhl']['new_targets']=0;changed['sports']['nhl']['sources'][0]['observed_at_utc']='b'
    assert not write_json_if_changed(path,changed,ignored_fields=ignored)
    changed['errors']=['source blocked']
    assert write_json_if_changed(path,changed,ignored_fields=ignored)


def test_alternating_report_calculator_ulp_does_not_write(tmp_path):
    path=tmp_path/'summary.json'
    original={'updated_at_utc':'first','v4':{'games':143,'accuracy':.6737588652482269,'brier':.20973800000000004,'log_loss':.6058300000000001}}
    assert write_json_if_changed(path,original,report_metrics=True)
    before=path.read_bytes();mtime=path.stat().st_mtime_ns
    for i in range(100):
        value={'updated_at_utc':str(i),'v4':{'games':143,'accuracy':.6737588652482268,'brier':.209738,'log_loss':.60583}} if i%2 else original
        assert not write_json_if_changed(path,value,report_metrics=True)
    assert path.read_bytes()==before and path.stat().st_mtime_ns==mtime
    changed=json.loads(json.dumps(original));changed['v4']['games']=144
    assert write_json_if_changed(path,changed,report_metrics=True)
    changed['v4']['brier']=.2101
    assert write_json_if_changed(path,changed,report_metrics=True)
    assert json.loads(path.read_text())['v4']['brier']==.2101


def test_metric_tolerance_is_opt_in_and_never_hides_probability_evidence(tmp_path):
    path=tmp_path/'summary.json'
    assert write_json_if_changed(path,{'brier':.2,'home_win_prob':.7,'source_sha':'a'},report_metrics=True)
    assert write_json_if_changed(path,{'brier':.2,'home_win_prob':.7000000000000001,'source_sha':'a'},report_metrics=True)
    assert write_json_if_changed(path,{'brier':.2,'home_win_prob':.7000000000000001,'source_sha':'b'},report_metrics=True)
    exact=tmp_path/'ledger.json'
    assert write_json_if_changed(exact,{'brier':.2})
    assert write_json_if_changed(exact,{'brier':.20000000000000004})
