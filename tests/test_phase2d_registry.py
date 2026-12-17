from datetime import datetime,timezone
from multiprocessing import get_context
import sqlite3
import pytest
from research.phase2d_20261217.registry import Registry,RegistryError,Conflict

class FixtureClock:
    def __init__(self,value='2027-01-01T10:00Z'):self.value=value
    def __call__(self):return self.value

def cohort(cid='test',model='candidate'):
    return dict(cohort_id=cid,sport='NHL',model_id=model,model_version='locked-v1',model_artifact_sha256='a'*64,activation_approved=False)
def game(**changes):
    return dict(game_id='nhl:1',sport='NHL',home_id='nhl:10',away_id='nhl:11',scheduled_start='2027-01-01T18:00Z',actual_start=None,status='pre',identity_status='verified',source={'url':'https://fixture.invalid/game','sha256':'b'*64},**changes)
def prediction(**changes):
    d=dict(cohort_id='test',game_id='nhl:1',home_id='nhl:10',away_id='nhl:11',model_id='candidate',model_version='locked-v1',model_artifact_sha256='a'*64,feature_manifest_sha256='c'*64,cutoff_at='2027-01-01T11:00Z',p_home=.6,p_away=.4,input_validation_status='verified',missingness_status='complete',source_observations=[{'observation_id':'source:1','first_observed_at':'2027-01-01T09:00Z','sha256':'d'*64}]);d.update(changes);return d
def result(**changes):
    d=dict(home_id='nhl:10',away_id='nhl:11',status='final',home_score=2,away_score=1,identity_status='verified',source={'url':'https://fixture.invalid/final','sha256':'e'*64});d.update(changes);return d
@pytest.fixture
def setup(tmp_path):
    clock=FixtureClock();r=Registry(tmp_path/'research.sqlite',mode='fixture',clock=clock);r.create_cohort(cohort());r.observe_game(game());r.register_eligible('test','nhl:1');return r,clock

def test_inactive_cohort_and_fixture_clock_cannot_activate(tmp_path):
    with pytest.raises(RegistryError,match='disabled'):Registry(tmp_path/'p.db',mode='prospective')
    with pytest.raises(RegistryError,match='fixture-only'):Registry(tmp_path/'p.db',clock=FixtureClock())
    r=Registry(tmp_path/'p.db',mode='fixture');d=cohort();d['activation_approved']=True
    with pytest.raises(RegistryError,match='inactive'):r.create_cohort(d)

def test_originals_revisions_are_append_only_and_unique(setup):
    r,clock=setup;first=r.record_prediction(prediction());clock.value='2027-01-01T11:30Z'
    second=r.record_prediction(prediction(cutoff_at='2027-01-01T12:00Z',p_home=.65,p_away=.35,previous_prediction_id=first['prediction_id']))
    assert second['revision']==1 and second['original_prediction_id']==first['prediction_id']
    saved=r.export_snapshot()['predictions'];assert saved[0]==first and len(saved)==2
    with pytest.raises(Conflict):r.record_prediction(prediction(cutoff_at='2027-01-01T12:00Z',previous_prediction_id=first['prediction_id']))
    with sqlite3.connect(r.path) as c:
        with pytest.raises(sqlite3.IntegrityError,match='append-only'):c.execute("UPDATE predictions SET payload='{}'")
        with pytest.raises(sqlite3.IntegrityError,match='append-only'):c.execute('DELETE FROM predictions')

def test_actual_creation_clock_cannot_be_backdated(setup):
    r,clock=setup
    with pytest.raises(RegistryError,match='generated'):r.record_prediction(prediction(created_at='2020-01-01T00:00Z'))
    first=r.record_prediction(prediction());assert first['created_at']=='2027-01-01T10:00:00+00:00'
    clock.value='2027-01-01T11:01Z'
    with pytest.raises(RegistryError,match='after cutoff'):r.record_prediction(prediction())

def test_live_actual_start_or_changed_opponents_block_even_with_future_schedule(setup):
    r,clock=setup;g=game();g.update(status='live',actual_start='2027-01-01T09:50Z');r.observe_game(g)
    with pytest.raises(RegistryError,match='already started'):r.record_prediction(prediction())
    g.update(status='pre',actual_start=None,scheduled_start='2027-01-02T18:00Z');r.observe_game(g)
    with pytest.raises(RegistryError,match='already started'):r.record_prediction(prediction())

def test_changed_opponent_and_postponement_are_not_silently_reconciled(setup):
    r,clock=setup;g=game();g['away_id']='nhl:12';r.observe_game(g)
    with pytest.raises(RegistryError,match='opponent'):r.record_prediction(prediction(away_id='nhl:12'))

def test_postponed_game_and_earliest_start_reopening_block(tmp_path):
    clock=FixtureClock();r=Registry(tmp_path/'shadow.db',mode='fixture',clock=clock);r.create_cohort(cohort());g=game();g['status']='postponed';r.observe_game(g);r.register_eligible('test','nhl:1')
    with pytest.raises(RegistryError,match='postponed'):r.record_prediction(prediction())
    clock.value='2027-01-01T19:00Z';g.update(status='pre',scheduled_start='2027-01-02T18:00Z');r.observe_game(g)
    with pytest.raises(RegistryError,match='earliest'):r.record_prediction(prediction(cutoff_at='2027-01-02T10:00Z'))

def test_source_and_probability_validation_and_locked_model(setup):
    r,_=setup
    for change in [dict(p_home=float('nan')),dict(p_away=.6),dict(model_artifact_sha256='f'*64),dict(input_validation_status='unknown'),dict(missingness_status='healthy'),dict(missingness_status='validated_fallback'),dict(source_observations=[dict(observation_id='future',first_observed_at='2027-01-01T12:00Z',sha256='d'*64)])]:
        with pytest.raises(RegistryError):r.record_prediction(prediction(**change))
    with pytest.raises(RegistryError,match='separately'):r.record_prediction(prediction(calibrated_p_home=.7,calibrated_p_away=.3))
    assert not r.export_snapshot()['predictions']

def test_final_grading_duplicate_settlement_and_official_corrections(setup):
    r,clock=setup;first=r.record_prediction(prediction())
    clock.value='2027-01-01T20:00Z'
    with pytest.raises(RegistryError,match='final-only'):r.grade('nhl:1',result(status='live'))
    settled=r.grade('nhl:1',result());assert r.grade('nhl:1',result())==settled
    with pytest.raises(RegistryError,match='provenance'):r.grade('nhl:1',result(home_score=1,away_score=2))
    correction=r.grade('nhl:1',result(home_score=1,away_score=2,correction_reason='official score correction',correction_evidence='receipt:2',source={'url':'https://fixture.invalid/corrected','sha256':'f'*64}))
    assert r.grade('nhl:1',result(home_score=1,away_score=2))==correction
    snapshot=r.export_snapshot();assert len(snapshot['grades'])==2 and correction['previous_grade_id']==settled['grade_id'];assert snapshot['predictions']==[first]

def test_blocks_are_visible_and_unchanged_poll_is_semantically_deduplicated(setup):
    r,_=setup;a=r.observe_game(game());b=r.observe_game(game());assert a==b
    d=dict(cohort_id='test',game_id='nhl:1',reason='missing history',details={'missing_features':['sq']});one=r.record_block(d);assert r.record_block(d)==one
    snapshot=r.export_snapshot();assert len(snapshot['eligible_games'])==1 and len(snapshot['blocks'])==1 and not snapshot['predictions']

def worker(path,queue):
    try:
        r=Registry(path,mode='fixture',clock=FixtureClock());r.record_prediction(prediction());queue.put('created')
    except Conflict:queue.put('duplicate')

def test_concurrent_processes_cannot_duplicate_original(setup):
    r,_=setup;context=get_context('spawn');queue=context.Queue();processes=[context.Process(target=worker,args=(str(r.path),queue)) for _ in range(4)]
    for p in processes:p.start()
    for p in processes:p.join(20);assert p.exitcode==0
    outcomes=[queue.get(timeout=5) for _ in processes];assert outcomes.count('created')==1 and outcomes.count('duplicate')==3
    assert len(r.export_snapshot()['predictions'])==1

def init_worker(path,queue):
    try:Registry(path,mode='fixture',clock=FixtureClock());queue.put('opened')
    except Exception as e:queue.put(type(e).__name__+':'+str(e))

def test_concurrent_first_initialization_has_one_schema_row(tmp_path):
    context=get_context('spawn');q=context.Queue();path=tmp_path/'new-shadow.db';ps=[context.Process(target=init_worker,args=(str(path),q)) for _ in range(4)]
    for p in ps:p.start()
    for p in ps:p.join(20);assert p.exitcode==0
    assert [q.get(timeout=5) for _ in ps]==['opened']*4
    with sqlite3.connect(path) as c:assert c.execute('SELECT COUNT(*) FROM metadata').fetchone()[0]==1

def test_foreign_database_is_rejected_without_changing_bytes(tmp_path):
    path=tmp_path/'foreign.sqlite'
    with sqlite3.connect(path) as c:c.execute('CREATE TABLE existing(value TEXT)');c.execute("INSERT INTO existing VALUES('preserve')")
    before=path.read_bytes()
    with pytest.raises(RegistryError,match='not an isolated'):Registry(path,mode='fixture')
    assert path.read_bytes()==before

def test_sibling_repository_and_public_storage_are_rejected(tmp_path):
    other=tmp_path/'another-production-repo';other.mkdir();(other/'.git').write_text('gitdir: /fixture')
    with pytest.raises(RegistryError,match='outside repository'):Registry(other/'data'/'new.sqlite',mode='fixture')
    with pytest.raises(RegistryError,match='research-shadow'):Registry(tmp_path/'public.sqlite')

def test_writer_wait_cannot_backdate_creation_before_expired_cutoff(setup):
    import threading
    r,clock=setup;held=sqlite3.connect(r.path);held.execute('BEGIN IMMEDIATE');started=threading.Event();out=[]
    def write():
        started.set()
        try:r.record_prediction(prediction());out.append('created')
        except RegistryError as e:out.append(str(e))
    thread=threading.Thread(target=write);thread.start();assert started.wait(2)
    clock.value='2027-01-01T11:01Z';held.commit();held.close();thread.join(5)
    assert out==['prediction arrived after cutoff'] and not r.export_snapshot()['predictions']

def test_schedule_reversion_appends_transition_instead_of_returning_old_state(setup):
    r,_=setup;a=r.export_snapshot()['schedules'][0];g=game();g['status']='postponed';b=r.observe_game(g);again=r.observe_game(game())
    assert len(r.export_snapshot()['schedules'])==3
    assert again['previous_schedule_observation_id']==b['schedule_observation_id'] and again['schedule_observation_id']!=a['schedule_observation_id']
    assert r.observe_game(game())==again and len(r.export_snapshot()['schedules'])==3
    assert r.record_prediction(prediction())['p_home']==.6

def test_supplied_source_clocks_and_publication_claims_cannot_gain_early_knowledge(setup):
    r,_=setup
    for key in ['acquisition_at','publication_at','revision_at','acquisition_time','publication_time','revision_time']:
        o={'observation_id':'future','first_observed_at':'2027-01-01T09:00Z','sha256':'d'*64,key:'2027-01-01T12:00Z','publication_evidence':'fixture source clock'}
        with pytest.raises(RegistryError,match='future source'):r.record_prediction(prediction(source_observations=[o]))
    o={'observation_id':'claim','first_observed_at':'2027-01-01T09:00Z','sha256':'d'*64,'publication_at':'2027-01-01T08:00Z'}
    with pytest.raises(RegistryError,match='source evidence'):r.record_prediction(prediction(source_observations=[o]))

def test_block_reason_reversion_is_retained_and_repeated_state_deduplicates(setup):
    r,_=setup;d=dict(cohort_id='test',game_id='nhl:1',reason='missing coordinates');a=r.record_block(d);b=r.record_block(dict(d,reason='source stale'));again=r.record_block(d)
    assert again['block_id']!=a['block_id'] and again['previous_block_id']==b['block_id']
    assert r.record_block(d)==again and len(r.export_snapshot()['blocks'])==3
