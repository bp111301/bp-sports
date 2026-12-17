"""Temporal/source/storage invariants using tiny deterministic fixtures, no network."""
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
import hashlib,json,sqlite3
import pandas as pd
import pytest,requests
from research.phase2b_20261216.core.contracts import Observation,as_of_join,eligibility
from research.phase2b_20261216.core.storage import RawStore,CaptureStore,write_dataset
from research.phase2b_20261216.core.identity import IdentityMap,Mapping,ordered_match
from research.phase2b_20261216.core.features import prior_summary,schedule_features,haversine_km
from research.phase2b_20261216.core.capture import capture,normalize_availability
from research.phase2b_20261216.core.acquisition import Fetcher,FetchError,AccessBlocked,RateLimited

def obs(**kw):
    x=Observation('source','https://example.org/data','sport:team:1','1','shots',10,'2024-01-01T20:00:00Z','2024-01-01T23:00:00Z',None,'2024-01-02T01:00:00Z','2024-01-02T01:01:00Z',None,'v1','valid','verified',None,'a'*64,'transform-v1','verified_point_in_time',event_id='g1')
    return replace(x,**kw)

def req(cut='2024-01-03T12:00:00Z',**kw):return dict(canonical_entity_id='sport:team:1',feature_id='shots',cutoff=cut,**kw)

def test_clocks_are_not_silently_interchanged():
    x=obs();assert x.publication_time is None and x.validate()==x
    assert eligibility(x,'2024-01-01T22:00:00Z')[0] is False
    with pytest.raises(ValueError):obs(first_observed_time='2024-01-02').validate()
    with pytest.raises(ValueError):obs(publication_time='2024-01-05T00:00:00Z').validate()
    with pytest.raises(ValueError):obs(revision_time='2024-01-05T00:00:00Z').validate()

def test_future_correction_never_backfills_old_cutoff():
    old=obs();new=obs(feature_value=20,first_observed_time='2024-01-04T01:00:00Z',acquisition_time='2024-01-04T01:01:00Z',revision_time='2024-01-04T00:00:00Z')
    assert as_of_join([req()],[new,old])[0]['feature_value']==10
    assert as_of_join([req('2024-01-05T00:00:00Z')],[old,new])[0]['feature_value']==20

def test_reconstruction_requires_explicit_development_policy_and_embargo():
    x=obs(evidence_class='conservatively_reconstructed',first_observed_time='2026-01-01T00:00:00Z',acquisition_time='2026-01-01T00:00:00Z',reconstruction_basis='previous completed game facts; arrival unknown')
    assert not eligibility(x,'2024-01-03T00:00:00Z')[0]
    assert eligibility(x,'2024-01-03T00:00:00Z',purpose='development',allow_reconstructed=True)[0]
    assert not eligibility(x,'2024-01-02T06:00:00Z',purpose='development',allow_reconstructed=True)[0]
    assert not eligibility(replace(x,evidence_class='research_retrospective'),'2024-01-03T00:00:00Z',purpose='development',allow_reconstructed=True)[0]
    assert not eligibility(replace(x,revision_time='2025-01-01T00:00:00Z'),'2024-01-03T00:00:00Z',purpose='development',allow_reconstructed=True)[0]

def test_future_forecast_distinct_from_actual_weather():
    forecast=obs(data_kind='forecast',feature_id='wind_forecast',event_time='2024-01-05T00:00:00Z',effective_time='2024-01-05T00:00:00Z')
    assert eligibility(forecast,'2024-01-03T00:00:00Z',effective_at='2024-01-05T00:00:00Z')[0]
    assert not eligibility(replace(forecast,data_kind='past_result'),'2024-01-03T00:00:00Z',effective_at='2024-01-05T00:00:00Z')[0]

def test_no_guessing_between_sources_or_same_clock_conflicts():
    assert as_of_join([req()],[obs(),obs(source_id='other')])[0]['quality']=='ambiguous_source'
    assert as_of_join([req(source_id='source')],[obs(),obs(source_id='other')])[0]['feature_value']==10
    assert as_of_join([req()],[obs(),obs(feature_value=99)])[0]['quality']=='conflicting_history'

def test_null_invalid_and_quarantined_not_zero():
    x=obs(feature_value=None,data_quality_status='missing',missingness_reason='source unavailable')
    assert as_of_join([req()],[x])[0]['feature_value'] is None
    with pytest.raises(ValueError):obs(feature_value=float('nan')).validate()
    assert not eligibility(obs(identity_validation_status='quarantined'),'2024-01-03T00:00:00Z')[0]

def test_raw_content_hash_deduplication_and_corruption(tmp_path):
    store=RawStore(tmp_path);a=store.put(b'payload');before=Path(a['path']).stat().st_mtime_ns;b=store.put(b'payload');assert a==b and Path(b['path']).stat().st_mtime_ns==before
    assert a['sha256']==hashlib.sha256(b'payload').hexdigest()
    Path(a['path']).write_bytes(b'corrupt')
    with pytest.raises(ValueError):store.put(b'payload')

def test_100_poll_noops_preserve_first_capture_and_database(tmp_path):
    s=CaptureStore(tmp_path/'events.sqlite');first,added=s.record(obs());assert added
    before=(tmp_path/'events.sqlite').read_bytes()
    for _ in range(100):
        saved,added=s.record(obs(first_observed_time='2024-01-03T01:00:00Z',acquisition_time='2024-01-03T01:01:00Z',raw_payload_hash='b'*64));assert not added and saved==first
    assert before==(tmp_path/'events.sqlite').read_bytes() and len(s.read())==1

def test_correction_appends_previous_value_and_no_same_clock_rewrite(tmp_path):
    s=CaptureStore(tmp_path/'events.sqlite');old,_=s.record(obs())
    with pytest.raises(ValueError):s.record(obs(feature_value=99))
    new,changed=s.record(obs(feature_value=11,first_observed_time='2024-01-03T00:00:00Z',acquisition_time='2024-01-03T00:01:00Z'))
    assert changed and new['previous_observed_value']==10 and new['previous_observation_id']==old['observation_id'] and s.read()[0]==old
    with sqlite3.connect(s.path) as db:
        with pytest.raises(sqlite3.IntegrityError):db.execute('DELETE FROM observations')

def test_exact_dated_identity_and_orientation():
    mapping=IdentityMap([Mapping('s','old','club:1','2020-01-01T00:00:00Z','2024-01-01T00:00:00Z','official alias'),Mapping('s','new','club:1','2024-01-01T00:00:00Z',None,'official change')])
    assert mapping.resolve('s','old','2023-01-01T00:00:00Z')=='club:1'
    with pytest.raises(ValueError):mapping.resolve('s','old','2025-01-01T00:00:00Z')
    with pytest.raises(ValueError):mapping.resolve('s','name-only','2025-01-01T00:00:00Z')
    assert ordered_match('g','h','a',dict(event_id='g',home_id='h',away_id='a'))
    with pytest.raises(ValueError):ordered_match('g','a','h',dict(event_id='g',home_id='h',away_id='a'))

def test_rolling_excludes_target_future_and_late_correction():
    def row(g,t,v,seen='2024-01-02T00:00:00Z'):return dict(event_id=g,entity_id='team',completed_at=t,observed_at=seen,identity_status='verified',status='final',season=2024,shots=v)
    rows=[row('prior','2024-01-01T00:00:00Z',10),row('prior','2024-01-01T00:00:00Z',100,'2024-01-05T00:00:00Z'),row('target','2024-01-01T00:00:00Z',999),row('future','2024-01-08T00:00:00Z',999)]
    x=prior_summary(rows,'team','2024-01-03T00:00:00Z','shots',target_event_id='target',season=2024)
    assert x['value']==10 and x['used_games']==1
    assert prior_summary(rows,'team','2024-01-03T00:00:00Z','shots',target_event_id='target',season=2025)['value'] is None

def test_schedule_postponement_and_partial_history_not_false_rest():
    rows=[dict(entity_id='t',event_id='old',start_time='2024-01-01T20:00:00Z',observed_at='2024-01-02T00:00:00Z',status='final',identity_status='verified',venue_role='away'),dict(entity_id='t',event_id='next',start_time='2024-01-05T20:00:00Z',observed_at='2024-01-02T00:00:00Z',status='scheduled',identity_status='verified',venue_role='home')]
    out=schedule_features(rows,'t','next','2024-01-04T00:00:00Z');assert out['rest_days'] is None and out['observed_gap_days']==4 and out['travel_km'] is None
    assert schedule_features(rows,'t','next','2024-01-04T00:00:00Z',history_complete=True)['rest_days']==3
    rows.append(dict(rows[-1],start_time='2024-01-07T20:00:00Z',observed_at='2024-01-04T01:00:00Z',status='postponed'))
    assert schedule_features(rows,'t','next','2024-01-04T02:00:00Z')['quality']=='blocked'
    assert schedule_features(rows,'t','next','2024-01-05T20:00:00Z')['quality']=='blocked'
    assert haversine_km((0,0),(0,0))==0

def test_dataset_hash_reproducibility_and_no_overwrite(tmp_path):
    frame=pd.DataFrame({'id':['1','2'],'value':[None,2.]});a=write_dataset(frame,tmp_path/'v1.parquet',{'transform':'v1'});b=write_dataset(frame,tmp_path/'v2.parquet',{'transform':'v1'});assert a['sha256']==b['sha256']
    with pytest.raises(FileExistsError):write_dataset(frame,tmp_path/'v1.parquet',{})

def test_manual_capture_cannot_backdate_and_status_not_probability(tmp_path):
    body=obs().to_dict()
    for k in ['source_id','source_url','first_observed_time','acquisition_time','raw_payload_hash']:body.pop(k)
    body['evidence_class']='conservatively_reconstructed';body['reconstruction_basis']='older factual box record'
    a=capture(b'raw',[body],root=tmp_path,source_id='source',source_url='https://example.org');b=capture(b'raw',[body],root=tmp_path,source_id='source',source_url='https://example.org')
    assert a['changed_count']==1 and b['changed_count']==0
    with pytest.raises(ValueError):capture(b'raw',[dict(body,first_observed_time='2024-01-01T00:00:00Z')],root=tmp_path,source_id='source',source_url='https://example.org')
    assert normalize_availability('Questionable')['availability_probability'] is None
    assert normalize_availability('day to day')['normalized_status']=='Unknown'

class Response:
    def __init__(self,status=200,body=b'abc',headers=None,interrupt=False):self.status_code=status;self.body=body;self.headers=headers or {};self.interrupt=interrupt
    def iter_content(self,chunk_size):
        yield self.body
        if self.interrupt:raise requests.ConnectionError('simulated interruption')
    def close(self):pass
class Session:
    def __init__(self,items):self.items=iter(items);self.calls=[]
    def get(self,url,**kw):self.calls.append((url,kw));return next(self.items)
def fetcher(tmp_path,responses):
    session=Session(responses);return Fetcher(tmp_path,session=session,sleep=lambda _:None),session

def test_acquisition_budget_cache_and_conditional_noop(tmp_path):
    f,s=fetcher(tmp_path,[Response(headers={'ETag':'v1','Content-Length':'3'}),Response(304)])
    a=f.fetch('https://example.org/data','s',access_allowed=True,min_interval=0);b=f.fetch('https://example.org/data','s',access_allowed=True,min_interval=0);assert b['cache_hit'] and len(s.calls)==1
    c=f.fetch('https://example.org/data','s',access_allowed=True,min_interval=0,refresh=True);assert c['not_modified'] and c['first_observed_time']==a['first_observed_time'];assert s.calls[1][1]['headers']['If-None-Match']=='v1'

def test_interrupted_resume_range_and_ignored_range(tmp_path):
    f,s=fetcher(tmp_path,[Response(body=b'ab',headers={'ETag':'v1','Content-Length':'4'},interrupt=True),Response(206,b'cd',{'ETag':'v1','Content-Length':'2','Content-Range':'bytes 2-3/4'})])
    with pytest.raises(requests.ConnectionError):f.fetch('https://example.org/data','s',access_allowed=True,min_interval=0)
    a=f.fetch('https://example.org/data','s',access_allowed=True,min_interval=0);assert Path(a['path']).read_bytes()==b'abcd' and s.calls[1][1]['headers']['Range']=='bytes=2-'
    g,t=fetcher(tmp_path/'second',[Response(body=b'ab',headers={'ETag':'old'},interrupt=True),Response(body=b'new',headers={'ETag':'new'})])
    with pytest.raises(requests.ConnectionError):g.fetch('https://example.org/data','s',access_allowed=True,min_interval=0)
    assert Path(g.fetch('https://example.org/data','s',access_allowed=True,min_interval=0)['path']).read_bytes()==b'new'

def test_source_limits_401_403_429_and_no_implicit_bypass(tmp_path):
    f,s=fetcher(tmp_path,[Response(429,headers={'Retry-After':'3600'}),Response(403),Response(401),Response(body=b'abcd',headers={'Content-Length':'4'})])
    with pytest.raises(AccessBlocked):f.fetch('https://example.org/data','s')
    assert not s.calls
    with pytest.raises(RateLimited) as x:f.fetch('https://example.org/data','s',access_allowed=True,min_interval=0)
    assert x.value.retry_after=='3600'
    for _ in range(2):
        with pytest.raises(AccessBlocked):f.fetch('https://example.org/data','s',access_allowed=True,min_interval=0)
    with pytest.raises(FetchError):f.fetch('https://example.org/data','s',access_allowed=True,min_interval=0,max_bytes=2)
    assert len(s.calls)==4

def test_mismatched_resume_and_unapproved_redirect_block(tmp_path):
    f,s=fetcher(tmp_path,[Response(body=b'ab',headers={'ETag':'v1'},interrupt=True),Response(206,b'cd',{'ETag':'other','Content-Range':'bytes 2-3/4'}),Response(302,headers={'Location':'https://restricted.example/data'})])
    with pytest.raises(requests.ConnectionError):f.fetch('https://example.org/data','s',access_allowed=True,min_interval=0)
    with pytest.raises(FetchError):f.fetch('https://example.org/data','s',access_allowed=True,min_interval=0)
    with pytest.raises(AccessBlocked):f.fetch('https://example.org/other','s',access_allowed=True,min_interval=0)

def test_normalization_can_follow_acquisition_without_backdating_availability():
    x=obs(first_observed_time='2024-01-02T02:00:00Z',acquisition_time='2024-01-02T01:00:00Z')
    assert x.validate()==x
    assert not eligibility(x,'2024-01-02T01:30:00Z')[0]
    assert eligibility(x,'2024-01-02T03:00:00Z')[0]

def test_date_only_event_is_preserved_unknown_and_stale_feature_blocks():
    x=obs(event_time=None,data_quality_status='limited',missingness_reason='date-only source')
    assert not eligibility(x,'2024-01-03T00:00:00Z')[0]
    assert eligibility(x,'2024-01-03T00:00:00Z')[1]=='missing precise event clock'
    assert not eligibility(obs(data_quality_status='stale'),'2024-01-03T00:00:00Z')[0]

def test_weak_etag_does_not_authorize_unsafe_resume(tmp_path):
    f,s=fetcher(tmp_path,[Response(body=b'ab',headers={'ETag':'W/"v1"'},interrupt=True),Response(body=b'complete',headers={'ETag':'W/"v1"'})])
    with pytest.raises(requests.ConnectionError):f.fetch('https://example.org/data','s',access_allowed=True,min_interval=0)
    out=f.fetch('https://example.org/data','s',access_allowed=True,min_interval=0)
    assert 'Range' not in s.calls[1][1]['headers'] and Path(out['path']).read_bytes()==b'complete'

def test_incremental_partitions_reuse_and_preserve_prior_versions(tmp_path):
    from research.phase2b_20261216.core.storage import IncrementalFeatures
    s=IncrementalFeatures(tmp_path);calls=[]
    def build():calls.append(1);return pd.DataFrame({'value':[2.]})
    a=s.build('NBA/2024',['a'*64],'c'*64,build);b=s.build('NBA/2024',['a'*64],'c'*64,build)
    assert len(calls)==1 and b['cache_hit']
    c=s.build('NBA/2024',['b'*64],'c'*64,build);assert len(calls)==2 and c['path']!=a['path'] and Path(a['path']).exists()
    Path(c['path']).write_bytes(b'corrupt')
    with pytest.raises(ValueError):s.build('NBA/2024',['b'*64],'c'*64,build)

def test_report_clock_url_only_updates_do_not_create_feature_transition(tmp_path):
    s=CaptureStore(tmp_path/'s.sqlite');old,_=s.record(obs())
    new,changed=s.record(obs(source_url='https://example.org/report-new',publication_time='2024-01-03T00:00:00Z',publication_evidence='provider report clock',first_observed_time='2024-01-03T01:00:00Z',acquisition_time='2024-01-03T01:00:00Z',revision_time='2024-01-03T00:00:00Z',raw_payload_hash='b'*64))
    assert not changed and new==old and len(s.read())==1

def test_unknown_canonical_entities_do_not_collide_and_legacy_policy_rejects(tmp_path):
    s=CaptureStore(tmp_path/'s.sqlite')
    a=obs(identity_validation_status='unverified',canonical_entity_id=None,provider_entity_id='raw1');b=replace(a,provider_entity_id='raw2')
    assert s.record(a)[1] and s.record(b)[1] and len(s.read())==2
    with pytest.raises(ValueError):s.record(replace(a,provider_entity_id=None))
    path=tmp_path/'legacy.sqlite'
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE observations(body TEXT)');db.execute("INSERT INTO observations VALUES('old')")
    before=path.read_bytes()
    with pytest.raises(ValueError,match='legacy'):CaptureStore(path)
    assert path.read_bytes()==before
