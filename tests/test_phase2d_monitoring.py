from copy import deepcopy
from pathlib import Path
import json
import pytest
from research.phase2d_20261217.monitoring import build_report,write_report,probability_metrics

NOW='2027-01-10T12:00:00Z'
def snapshot():
    cohorts=[{'cohort_id':x,'sport':'NHL','model_id':x,'model_version':'v1','model_artifact_sha256':x*64,'classification':'fixture','activation_approved':False,'created_at':'2027-01-01T00:00:00Z'} for x in ['a','b']]
    schedules=[];eligible=[];predictions=[];grades=[]
    for i,day in enumerate([2,3,4,5,6,11],1):
        gid=str(i);start=f'2027-01-{day:02d}T18:00:00Z';cutoff=f'2027-01-{day:02d}T17:00:00Z'
        schedules.append({'game_id':gid,'sport':'NHL','home_id':'H'+gid,'away_id':'A'+gid,'scheduled_start':start,'status':'pre','identity_status':'verified','actual_start':None,'observed_at':'2027-01-01T00:00:00Z'})
        eligible.extend({'cohort_id':c,'game_id':gid,'eligible_at':'2027-01-01T01:00:00Z'} for c in ['a','b'])
        if i in [1,2,3]:
            for c,p in [('a',.6),('b',.4)]:
                pred={'prediction_id':c+gid,'cohort_id':c,'game_id':gid,'model_id':c,'model_version':'v1','model_artifact_sha256':c*64,'home_id':'H'+gid,'away_id':'A'+gid,'p_home':p,'p_away':1-p,'created_at':f'2027-01-{day:02d}T16:00:00Z','cutoff_at':cutoff,'scheduled_start':start,'input_validation_status':'verified','missingness_status':'complete','source_observations':[{'first_observed_at':f'2027-01-{day:02d}T15:00:00Z'}],'revision':0,'original_prediction_id':c+gid,'classification':'fixture'}
                predictions.append(pred)
            if i<3:grades.append({'grade_id':'g'+gid,'game_id':gid,'home_id':'H'+gid,'away_id':'A'+gid,'home_score':2,'away_score':1,'status':'final','graded_at':f'2027-01-{day:02d}T22:00:00Z','previous_grade_id':None})
    blocks=[{'block_id':'blocked4','cohort_id':'a','game_id':'4','model_id':'a','reason':'source_unavailable','created_at':'2027-01-05T17:00:00Z','details':{'failure_class':'source'}}]
    return dict(cohorts=cohorts,schedules=schedules,eligible_games=eligible,predictions=predictions,grades=grades,blocks=blocks)

def test_coverage_keeps_blocked_missing_and_pending_separate():
    r=build_report(snapshot(),'a',NOW,'b',bootstrap_draws=20);x=r['cumulative']
    assert r['registered_eligible_games']==6 and r['not_yet_due_games']==1
    assert (x['eligible_games'],x['predicted_games'],x['blocked_games'],x['missing_games'])==(5,3,1,1)
    assert x['coverage']==.6 and x['graded_games']==2 and x['source_failures']==1
    assert x['initial']['wins']==2 and x['paired_initial']['helpful_flips']==2
    assert x['feature_age']['n']==0 and x['feature_freshness_unknown_observations']==3
    assert x['receipt_age']['max_seconds']==3600
    assert r['qualification_claim'] is False and r['classification']=='fixture'

def test_cutoff_mismatch_does_not_invent_control_comparison():
    d=snapshot();next(p for p in d['predictions'] if p['prediction_id']=='b1')['cutoff_at']='2027-01-02T16:30:00Z'
    r=build_report(d,'a',NOW,'b',bootstrap_draws=20)['cumulative']
    assert r['paired_initial']['n']==1
    assert r['unmatched_or_ungraded_reasons']['same_cutoff_control_unavailable']==2

def test_grade_corrections_rescore_without_mutating_predictions():
    d=snapshot();before=deepcopy(d['predictions']);d['grades'].append({'grade_id':'correction1','game_id':'1','home_id':'H1','away_id':'A1','home_score':1,'away_score':2,'status':'final','graded_at':'2027-01-07T12:00:00Z','previous_grade_id':'g1','correction_reason':'official'})
    r=build_report(d,'a',NOW,'b',bootstrap_draws=20)['cumulative']
    assert r['initial']['wins']==1 and r['official_correction_games']==1
    assert d['predictions']==before
    old=build_report(d,'a','2027-01-06T12:00:00Z','b',bootstrap_draws=20)['cumulative']
    assert old['initial']['wins']==2

def test_nonfinal_and_wrong_identity_cannot_grade():
    d=snapshot();d['grades'][0]['status']='live';d['grades'][1]['away_id']='OTHER'
    r=build_report(d,'a',NOW,'b',bootstrap_draws=20)['cumulative']
    assert r['graded_games']==0
    assert r['unmatched_or_ungraded_reasons']['nonfinal_result']==1
    assert r['unmatched_or_ungraded_reasons']['grade_identity_mismatch']==1

def test_initial_closing_flip_and_only_exact_cutoff_control():
    d=snapshot();a=deepcopy(next(p for p in d['predictions'] if p['prediction_id']=='a1'));a.update(prediction_id='a1r1',created_at='2027-01-02T16:30:00Z',cutoff_at='2027-01-02T17:30:00Z',revision=1,previous_prediction_id='a1',p_home=.3,p_away=.7)
    d['predictions'].append(a)
    r=build_report(d,'a',NOW,'b',bootstrap_draws=20)['cumulative']
    assert r['initial']['wins']==2 and r['closing']['wins']==1
    assert r['initial_vs_closing']['harmful_flips']==1
    assert r['paired_initial']['n']==2 and r['paired_closing']['n']==1

def test_future_or_invalid_source_predictions_remain_in_denominator():
    d=snapshot();d['predictions'][0]['source_observations'][0]['first_observed_at']='2027-01-02T16:01:00Z'
    r=build_report(d,'a',NOW,'b',bootstrap_draws=20)
    assert r['cumulative']['predicted_games']==2
    assert r['invalid_prediction_records'][0]['reason']=='future_source_observation'
    assert r['cumulative']['eligible_games']==5

def test_temporal_windows_and_unknown_schedule_visible():
    d=snapshot();d['eligible_games'].append({'cohort_id':'a','game_id':'unknown','eligible_at':'2027-01-07T00:00:00Z'})
    r=build_report(d,'a',NOW,'b',bootstrap_draws=20)
    assert r['unknown_schedule_games']==['unknown']
    assert r['rolling_7_days']['eligible_games']==5
    assert sum(v['eligible_games'] for v in r['daily'])==r['cumulative']['eligible_games']==6
    assert r['rolling_30_days']['eligible_games']==6

def test_snapshot_cannot_mix_fixture_and_operational_control():
    d=snapshot();d['cohorts'][1]['classification']='operational_testing'
    with pytest.raises(ValueError,match='mix fixture'):build_report(d,'a',NOW,'b')

def test_zero_probability_log_loss_is_not_artificially_capped():
    m=probability_metrics([({'p_home':0.},{'home_score':2,'away_score':1})])
    assert m['log_loss'] is None and m['infinite_log_loss_count']==1 and m['brier']==1

def test_versioned_report_json_csv_and_no_overwrite(tmp_path):
    d=snapshot();r=build_report(d,'a',NOW,'b',bootstrap_draws=20);h=write_report(r,tmp_path/'v1')
    assert all(len(v)==64 for v in h.values())
    assert json.loads((tmp_path/'v1/report.json').read_text())['classification']=='fixture'
    with pytest.raises(FileExistsError):write_report(r,tmp_path/'v1')

def test_registry_export_end_to_end_is_read_only_and_keeps_denominator(tmp_path):
    from research.phase2d_20261217.registry import Registry
    from datetime import datetime
    import hashlib
    clock=[datetime.fromisoformat('2027-01-01T12:00:00+00:00')]
    db=tmp_path/'registry.sqlite';reg=Registry(db,mode='fixture',clock=lambda:clock[0])
    for c in ['a','b']:
        reg.create_cohort({'cohort_id':c,'sport':'NHL','model_id':c,'model_version':'v1','model_artifact_sha256':c*64,'activation_approved':False})
    for gid in ['1','2']:
        reg.observe_game({'game_id':gid,'sport':'NHL','home_id':'H'+gid,'away_id':'A'+gid,'scheduled_start':'2027-01-02T18:00:00Z','status':'pre','identity_status':'verified','source':{'url':'https://example.com/fixture','sha256':'c'*64}})
        for c in ['a','b']:reg.register_eligible(c,gid)
    for c,p in [('a',.6),('b',.4)]:
        reg.record_prediction({'cohort_id':c,'game_id':'1','model_id':c,'model_version':'v1','model_artifact_sha256':c*64,'feature_manifest_sha256':'e'*64,'home_id':'H1','away_id':'A1','p_home':p,'p_away':1-p,'cutoff_at':'2027-01-02T17:00:00Z','input_validation_status':'verified','missingness_status':'complete','source_observations':[{'observation_id':'fixture1','first_observed_at':'2027-01-01T11:00:00Z','sha256':'d'*64}]})
    reg.record_block({'cohort_id':'a','game_id':'2','reason':'unknown_source','details':{'failure_class':'source'}})
    clock[0]=datetime.fromisoformat('2027-01-02T22:00:00+00:00')
    reg.grade('1',{'home_id':'H1','away_id':'A1','home_score':3,'away_score':1,'status':'final','identity_status':'verified','source':{'url':'https://example.com/fixture-final','sha256':'f'*64}})
    before=hashlib.sha256(db.read_bytes()).hexdigest();export=reg.export_snapshot()
    r=build_report(export,'a','2027-01-03T00:00:00Z','b',bootstrap_draws=20)
    assert r['cumulative']['eligible_games']==2 and r['cumulative']['coverage']==.5
    assert r['cumulative']['paired_initial']['n']==1 and r['cumulative']['paired_initial']['helpful_flips']==1
    assert hashlib.sha256(db.read_bytes()).hexdigest()==before

def test_same_cutoff_labels_do_not_hide_hours_apart_creation():
    d=snapshot();p=next(p for p in d['predictions'] if p['prediction_id']=='b1');p['created_at']='2027-01-02T14:00:00Z';p['source_observations'][0]['first_observed_at']='2027-01-02T13:00:00Z'
    r=build_report(d,'a',NOW,'b',bootstrap_draws=20)
    assert r['max_control_creation_gap_seconds']==300
    assert r['cumulative']['paired_initial']['n']==1
    assert r['cumulative']['unmatched_or_ungraded_reasons']['control_creation_time_not_comparable']==2
    wide=build_report(d,'a',NOW,'b',bootstrap_draws=20,max_control_creation_gap_seconds=10000)
    assert wide['cumulative']['paired_initial']['n']==2

@pytest.mark.parametrize('clock_key',['first_observed_time','acquisition_at','acquisition_time','publication_at','publication_time','revision_at','revision_time'])
def test_all_future_source_knowledge_clocks_reject_prediction(clock_key):
    d=snapshot();d['predictions'][0]['source_observations'][0][clock_key]='2027-01-02T16:01:00Z'
    r=build_report(d,'a',NOW,'b',bootstrap_draws=20)
    assert r['cumulative']['predicted_games']==2
    assert r['invalid_prediction_records'][0]['reason']=='future_source_observation'
