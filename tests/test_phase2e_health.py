from datetime import datetime,timedelta,timezone
import hashlib,json,multiprocessing,sqlite3
import pytest
from research.phase2e_20261217.health import HealthStore,health_report,owner_summary

class Clock:
 def __init__(self):self.now=datetime(2030,1,1,tzinfo=timezone.utc)
 def __call__(self):return self.now
 def advance(self,seconds):self.now+=timedelta(seconds=seconds)

def store(tmp_path,**kwargs):
 clock=Clock();s=HealthStore(tmp_path/'health.sqlite',mode='fixture',clock=clock)
 s.configure_collector('nhl',enabled=True,review_status='approved',fresh_after_seconds=60,stale_after_seconds=120,sport='NHL',**kwargs)
 return s,clock

def test_failure_does_not_refresh_success_and_recovers_once(tmp_path):
 s,c=store(tmp_path);s.record_attempt('nhl','1','success',http_status=200,records_seen=10,new_observations=10);first=s.snapshot()['collectors'][0]['last_success_at']
 c.advance(1);s.record_attempt('nhl','2','failure',reason='provider_unavailable',http_status=503);a=s.snapshot();assert a['collectors'][0]['last_success_at']==first;assert a['collectors'][0]['state']=='temporarily_unavailable'
 count=len(a['transitions']);c.advance(1);s.record_attempt('nhl','3','failure',reason='provider_unavailable',http_status=503);assert len(s.snapshot()['transitions'])==count
 assert s.snapshot()['collectors'][0]['consecutive_failures']==2
 c.advance(1);s.record_attempt('nhl','4','success',http_status=200);assert s.snapshot()['transitions'][-1]['kind']=='recovered';assert s.snapshot()['collectors'][0]['consecutive_failures']==0
 assert s.snapshot()['activated_collectors']==0

def test_stale_tick_deduplicates_and_snapshot_never_writes(tmp_path):
 s,c=store(tmp_path);s.record_attempt('nhl','1','success',http_status=200);c.advance(61);assert s.snapshot()['collectors'][0]['state']=='delayed';s.check_health();n=len(s.snapshot()['transitions']);assert s.check_health()==[]
 c.advance(60);assert s.snapshot()['collectors'][0]['state']=='stale';s.check_health();assert len(s.snapshot()['transitions'])==n+1
 before=hashlib.sha256(s.path.read_bytes()).hexdigest();s.snapshot();assert hashlib.sha256(s.path.read_bytes()).hexdigest()==before

def test_old_success_stales_even_after_failed_poll(tmp_path):
 s,c=store(tmp_path);s.record_attempt('nhl','1','success',http_status=200);c.advance(121);s.record_attempt('nhl','2','failure',http_status=500)
 h=s.snapshot()['collectors'][0];assert h['state']=='stale';assert h['source_availability']=='temporarily_unavailable'

def test_rate_limit_and_resource_defer_preserve_history(tmp_path):
 s,c=store(tmp_path);s.record_attempt('nhl','1','success',http_status=200);c.advance(1);s.record_attempt('nhl','2','delayed',http_status=429,reason='retry after 60 seconds',resource={'requests':1,'response_body_bytes':12,'elapsed_seconds':.1})
 h=s.snapshot()['collectors'][0];assert h['state']=='delayed';assert h['last_success_at']!=h['last_attempt_at'];assert h['resource_consumption']['requests']==1
 c.advance(1);s.record_attempt('nhl','3','delayed',http_status=429,reason='retry after 120 seconds');assert len(s.snapshot()['transitions'])==3

def test_disabled_and_under_review_not_activated_by_success(tmp_path):
 s=HealthStore(tmp_path/'health.sqlite',mode='fixture',clock=Clock());s.configure_collector('nba');s.record_attempt('nba','1','success',http_status=200)
 assert s.snapshot()['collectors'][0]['state']=='under_review'
 s.configure_collector('nba',enabled=False,review_status='approved');assert s.snapshot()['collectors'][0]['state']=='disabled';assert s.snapshot()['activated_collectors']==0
 with pytest.raises(ValueError,match='activation evidence'):s.configure_collector('nba',enabled=True,review_status='approved',activated=True)

def test_schema_identity_block_and_counts(tmp_path):
 s,c=store(tmp_path);s.record_attempt('nhl','1','success',http_status=200,records_seen=10,new_observations=2,coverage_expected=10,coverage_observed=8)
 h=s.snapshot()['collectors'][0];assert h['duplicate_observation_rate']==.8;assert h['coverage']==.8
 c.advance(1);s.record_attempt('nhl','2','failure',schema_changed=True,missing_count=3,storage={'bytes_available':0,'quota_bytes':100})
 assert s.snapshot()['collectors'][0]['state']=='blocked'
 c.advance(1);s.record_attempt('nhl','3','blocked',identity_conflict=True);assert s.snapshot()['collectors'][0]['reason']=='identity_conflict'

def test_attempt_id_idempotent_restart_and_immutable(tmp_path):
 s,c=store(tmp_path);first=s.record_attempt('nhl','1','success',http_status=200);c.advance(1);assert s.record_attempt('nhl','1','success',http_status=200)==first
 with pytest.raises(ValueError,match='ID conflict'):s.record_attempt('nhl','1','failure')
 reopened=HealthStore(s.path,mode='fixture',clock=c);assert reopened.snapshot()['collectors'][0]['attempts']==1
 with sqlite3.connect(s.path) as db:
  with pytest.raises(sqlite3.IntegrityError):db.execute('DELETE FROM attempts')

def test_counter_clock_and_secret_guards(tmp_path):
 s,c=store(tmp_path)
 for kw in [{'new_observations':2,'records_seen':1},{'http_status':503},{'storage':{'write_succeeded':False}},{'attempted_at':'2020-01-01T00:00Z'},{'url':'https://example.org/?token=abc'},{'resource':{'token':'secret'}}]:
  with pytest.raises(ValueError):s.record_attempt('nhl','1','success',**kw)
 assert s.snapshot()['collectors'][0]['attempts']==0

def worker(path,queue):
 try:
  s=HealthStore(path,mode='fixture');s.configure_collector('x',enabled=True,review_status='approved');s.record_attempt('x','same-run','success',http_status=200);queue.put(True)
 except Exception as e:queue.put(str(e))

def test_concurrent_initialization_and_duplicate_run(tmp_path):
 ctx=multiprocessing.get_context('spawn');q=ctx.Queue();path=tmp_path/'race.sqlite';jobs=[ctx.Process(target=worker,args=(path,q)) for _ in range(4)]
 for p in jobs:p.start()
 for p in jobs:p.join(15);assert p.exitcode==0
 assert [q.get(timeout=2) for _ in jobs]==[True]*4
 s=HealthStore(path,mode='fixture');assert s.snapshot()['collectors'][0]['attempts']==1

def test_historical_asof_and_plain_reducer(tmp_path):
 s,c=store(tmp_path);before=c.now;c.advance(1);s.record_attempt('nhl','1','success',http_status=200);assert s.snapshot(before.isoformat())['collectors'][0]['last_success_at'] is None
 events=[{'collector_id':'x','attempt_id':'1','outcome':'blocked','at':c.now.isoformat(),'reason':'source_policy_unverified'}]
 r=health_report(events,c.now.isoformat(),{'x':{'enabled':True,'review_status':'approved','fresh_after_seconds':60,'stale_after_seconds':120}})
 assert r['collectors'][0]['state']=='blocked';assert 'source_policy_unverified' in owner_summary(r);assert r['notification_sending_enabled'] is False

def test_health_database_cannot_mix_fixture_and_operational_modes(tmp_path):
 path=tmp_path/'bp-phase2e-data'/'health.sqlite';s=HealthStore(path,mode='fixture');s.configure_collector('x');before=path.read_bytes()
 with pytest.raises(ValueError,match='mode mismatch'):HealthStore(path,mode='operational')
 assert path.read_bytes()==before

def test_explicit_source_policy_block_has_blocked_health_state(tmp_path):
 s=HealthStore(tmp_path/'h.sqlite',mode='fixture',clock=Clock());s.configure_collector('x',enabled=False,review_status='blocked')
 assert s.snapshot()['collectors'][0]['state']=='blocked'

def test_missing_resource_metrics_remain_unknown_not_free_zero(tmp_path):
 s,c=store(tmp_path);s.record_attempt('nhl','1','blocked',reason='policy_unverified')
 h=s.snapshot()['collectors'][0];assert h['resource_consumption']['requests'] is None;assert h['resource_reporting_attempts']['requests']==0
 c.advance(1);s.record_attempt('nhl','2','blocked',reason='policy_unverified',resource={'requests':0,'response_body_bytes':0,'elapsed_seconds':.01})
 h=s.snapshot()['collectors'][0];assert h['resource_consumption']['requests']==0;assert h['resource_reporting_attempts']['requests']==1;assert h['attempts']==2

def test_equal_clock_attempts_use_actual_append_order_not_identifier_sort(tmp_path):
 s,c=store(tmp_path);s.record_attempt('nhl','run-9','failure',http_status=503,reason='outage');s.record_attempt('nhl','run-10','success',http_status=200)
 h=s.snapshot()['collectors'][0];assert h['state']=='healthy';assert h['consecutive_failures']==0
