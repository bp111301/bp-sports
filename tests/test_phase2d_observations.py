import hashlib,json,multiprocessing,sqlite3
from datetime import datetime,timedelta,timezone
from pathlib import Path
import pytest
from research.phase2d_20261217.observations import ObservationArchive


def record(value='Questionable'):
    return {'canonical_entity_id':'NBA:espn:player:1','provider_entity_id':'1','event_id':'game:1',
            'feature_id':'reported_status','feature_value':value,'event_time':'2030-01-01T00:00:00Z',
            'effective_time':None,'publication_time':None,'revision_time':None,
            'source_version':'fixture-v1','data_quality_status':'limited','identity_validation_status':'verified',
            'missingness_reason':None,'transformation_version':'fixture-v1','evidence_class':'verified_point_in_time',
            'publication_evidence':None,'reconstruction_basis':None,'data_kind':'announcement','sport':'NBA'}


def archive(tmp_path):
    return ObservationArchive(tmp_path/'approved'/'archive',approved_root=tmp_path/'approved')


def capture(a,value='Questionable',**kw):
    return a.record_poll(json.dumps({'status':value}).encode(),[record(value)],source_id='fixture',source_url='https://example.org/fixture',**kw)


def worker(root,approved,queue):
    try:
        a=ObservationArchive(root,approved_root=approved)
        queue.put(capture(a)['changed_count'])
    except Exception as e:queue.put(type(e).__name__+':'+str(e))


def test_concurrent_first_writers_create_one_semantic_value(tmp_path):
    ctx=multiprocessing.get_context('spawn');q=ctx.Queue();approved=tmp_path/'approved';root=approved/'concurrent'
    workers=[ctx.Process(target=worker,args=(root,approved,q)) for _ in range(8)]
    for p in workers:p.start()
    for p in workers:p.join(15);assert p.exitcode==0
    results=[q.get(timeout=2) for _ in workers];assert sorted(results)==[0]*7+[1]
    a=ObservationArchive(root,approved_root=approved)
    assert len(a.observations())==1 and len(a.receipts())==8


def test_100_unchanged_polls_preserve_sqlite_bytes_and_first_seen(tmp_path):
    a=archive(tmp_path);first=capture(a);old=a.observations()[0];db=a.root/'observations.sqlite';before=hashlib.sha256(db.read_bytes()).hexdigest()
    for _ in range(100):assert capture(a)['changed_count']==0
    assert hashlib.sha256(db.read_bytes()).hexdigest()==before
    assert a.observations()==[old]
    assert len(a.receipts())==101
    assert first['writes_to_git'] is False


def test_clock_only_poll_headers_do_not_change_semantic_state(tmp_path):
    a=archive(tmp_path);capture(a,etag='v1');assert capture(a,etag='v2',http_last_modified='Fri, 01 Jan 2021 00:00:00 GMT')['changed_count']==0
    assert a.receipts()[-1]['publication_time'] is None
    assert a.observations()[0]['publication_time'] is None


def test_real_observed_transition_asof_and_immutable_triggers(tmp_path):
    a=archive(tmp_path);capture(a,'Questionable');old=a.observations()[0];capture(a,'Out');new=a.observations()[1]
    assert new['previous_observed_value']=='Questionable' and new['previous_observation_id']==old['observation_id']
    requests=[{'canonical_entity_id':old['canonical_entity_id'],'feature_id':'reported_status','source_id':'fixture','event_id':'game:1','cutoff':old['first_observed_time']}]
    assert a.as_of(requests)[0]['feature_value']=='Questionable'
    requests[0]['cutoff']=(datetime.fromisoformat(old['acquisition_time'])-timedelta(seconds=1)).isoformat()
    assert a.as_of(requests)[0]['quality']=='missing'
    with sqlite3.connect(a.root/'observations.sqlite') as db:
        with pytest.raises(sqlite3.IntegrityError):db.execute('UPDATE observations SET body=?',('{}',))
        with pytest.raises(sqlite3.IntegrityError):db.execute('DELETE FROM observations')


def test_backdate_and_future_publication_block_with_raw_receipt(tmp_path):
    a=archive(tmp_path);r=record();r['first_observed_time']='2000-01-01T00:00Z'
    with pytest.raises(ValueError,match='backdate'):a.record_poll(b'{}',[r],source_id='f',source_url='https://example.org/')
    assert not a.observations() and a.receipts()[0]['normalization_status']=='blocked'
    r=record();r['publication_time']='2099-01-01T00:00:00Z';r['publication_evidence']='fixture'
    with pytest.raises(ValueError,match='future publication'):a.record_poll(b'{}',[r],source_id='f',source_url='https://example.org/')
    assert len(a.receipts())==2 and not a.observations()


def test_failure_receipt_cannot_create_observation(tmp_path):
    a=archive(tmp_path)
    receipt=a.record_poll(None,[],source_id='f',source_url='https://example.org/',http_status=429,retry_after='60',failure_reason='rate limited')
    assert receipt['changed_count']==0 and a.receipts()[0]['payload'] is None
    with pytest.raises(ValueError):a.record_poll(None,[record()],source_id='f',source_url='https://example.org/',http_status=429)


def test_isolated_storage_path_and_symlink_escape_guards(tmp_path):
    approved=tmp_path/'approved';approved.mkdir()
    with pytest.raises(ValueError):ObservationArchive(tmp_path/'outside',approved_root=approved)
    (approved/'escape').symlink_to(tmp_path/'outside',target_is_directory=True)
    with pytest.raises(ValueError):ObservationArchive(approved/'escape'/'x',approved_root=approved)
    with pytest.raises(ValueError):ObservationArchive(approved,approved_root=approved)


def test_receipt_tampering_and_https_credentials_are_rejected(tmp_path):
    a=archive(tmp_path);r=capture(a);Path(r['receipt']['path']).write_text('{}')
    with pytest.raises(ValueError,match='corrupted'):a.receipts()
    with pytest.raises(ValueError):a.record_poll(b'{}',[],source_id='f',source_url='https://user:secret@example.org/')
    with pytest.raises(ValueError):a.record_poll(b'{}',[],source_id='f',source_url='http://example.org/')


def test_entire_normalization_batch_rejects_invalid_or_conflicting_values(tmp_path):
    a=archive(tmp_path);bad=record('Out');bad['publication_time']='2099-01-01T00:00:00Z';bad['publication_evidence']='fixture'
    with pytest.raises(ValueError):a.record_poll(b'{}',[record(),bad],source_id='f',source_url='https://example.org/')
    assert not a.observations()
    with pytest.raises(ValueError,match='conflicting same-stream'):a.record_poll(b'{}',[record(),record('Out')],source_id='f',source_url='https://example.org/')
    assert not a.observations() and len(a.receipts())==2


def test_lock_contention_fails_with_bounded_safe_retry(tmp_path):
    import fcntl
    a=ObservationArchive(tmp_path/'approved'/'short',approved_root=tmp_path/'approved',lock_timeout=.05)
    with (a.root/'.archive.lock').open('a+b') as f:
        fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        with pytest.raises(TimeoutError,match='safe retry'):a.observations()
        fcntl.flock(f.fileno(),fcntl.LOCK_UN)
    assert not a.observations()


def test_interrupted_multi_stream_batch_replays_without_overwriting_first_record(tmp_path,monkeypatch):
    from research.phase2d_20261217.observations import CaptureStore
    a=archive(tmp_path);two=record('Out');two['provider_entity_id']='2';two['canonical_entity_id']='NBA:espn:player:2'
    original=CaptureStore.record;count={'n':0}
    def interrupted(self,observation):
        count['n']+=1
        if count['n']==2:raise OSError('fixture disk interruption')
        return original(self,observation)
    monkeypatch.setattr(CaptureStore,'record',interrupted)
    with pytest.raises(OSError):a.record_poll(b'{}',[record(),two],source_id='f',source_url='https://example.org/')
    saved=a.observations();assert len(saved)==1
    monkeypatch.setattr(CaptureStore,'record',original)
    result=a.record_poll(b'{}',[record(),two],source_id='f',source_url='https://example.org/')
    assert result['changed_count']==1 and a.observations()[0]==saved[0]
    assert len(a.observations())==2 and len(a.receipts())==2


def test_collection_review_configuration_cannot_be_discovered_as_workflow():
    from research.phase2d_20261217.observations import REPOSITORY_ROOT
    p=REPOSITORY_ROOT/'research/phase2d_20261217/operations/collection.disabled.yml'
    assert '.github' not in p.parts and 'workflows' not in p.parts
    text=p.read_text()
    assert '\nenabled: false\n' in text and '\nentrypoint: null\n' in text
    assert not any(line.startswith(('on:','schedule:','jobs:')) for line in text.splitlines())
    plan=json.loads((p.parent/'event_aware_schedule_proposal_v1.json').read_text())
    assert not plan['enabled'] and not plan['workflow_installed'] and not plan['shadow_enabled']


def test_unexpected_normalizer_schema_is_blocked_and_raw_evidence_retained(tmp_path):
    a=archive(tmp_path)
    with pytest.raises(ValueError,match='normalization blocked'):a.record_poll(b'{"schema_changed":true}',[123],source_id='f',source_url='https://example.org/')
    assert a.receipts()[0]['normalization_status']=='blocked' and not a.observations()
    with pytest.raises(ValueError,match='credential-free'):a.record_poll(b'{}',[],source_id='f',source_url='https://example.org/?api_key=do-not-store')
