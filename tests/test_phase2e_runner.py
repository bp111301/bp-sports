from pathlib import Path
from datetime import datetime,timezone,timedelta
import hashlib,json,multiprocessing,sqlite3,time
import pytest
from research.phase2e_20261217.runner import Coordinator,Ledger,Blocked,retry_at

class Response:
 def __init__(self,status=200,payload=b'{"value":1}',headers=None):
  self.status_code=status;self.payload=payload;self.headers=headers or {'Content-Length':str(len(payload))};self.closed=False
 def iter_content(self,chunk_size=65536):yield self.payload
 def close(self):self.closed=True
class Transport:
 def __init__(self,responses=None):self.responses=list(responses or [Response()]);self.calls=0
 def get(self,url,**kw):
  self.calls+=1
  response=self.responses[min(self.calls-1,len(self.responses)-1)]
  if isinstance(response,BaseException):raise response
  return response

def record(payload):
 value=json.loads(payload)['value']
 return [{'canonical_entity_id':'NFL:fixture:1','provider_entity_id':'1','feature_id':'reported_value','feature_value':value,'event_time':None,'effective_time':None,'publication_time':None,'revision_time':None,'source_version':'fixture-v1','data_quality_status':'limited','identity_validation_status':'verified','missingness_reason':None,'transformation_version':'fixture-v1','evidence_class':'verified_point_in_time','event_id':None,'publication_evidence':None,'reconstruction_basis':None,'data_kind':'announcement','sport':'NFL'}]
def config(**kw):
 return dict({'collector_id':'fixture','source_id':'fixture','url':'https://example.org/data','fields':['reported_value'],'private_storage':True,'retention_days':7,'enabled':True,'max_requests_run':3,'max_requests_day':5,'max_bytes_run':3000,'max_bytes_day':5000,'max_response_bytes':1000,'max_storage_bytes':10_000_000,'max_seconds':10,'max_retries':1},**kw)
def policy(cfg,mode):return {'allowed':True,'raw_retention_allowed':True,'status':'fixture_approved','max_requests_day':5,'min_interval_seconds':0}
def storage():return {'ready':True,'private':True,'durable':True,'restore_verified':True,'free_or_cost_capped':True,'unattended_access_verified':True}
def coordinator(tmp_path,transport=None,**kw):
 approved=tmp_path/'approved';root=approved/'runner';return Coordinator(root,policy_gate=kw.pop('policy_gate',policy),storage_gate=kw.pop('storage_gate',storage),checkpoint=kw.pop('checkpoint',lambda p:{'verified':True}),approved_root=approved,fixture=True,transport=transport or Transport(),**kw)

def test_default_deny_calls_no_network_or_freshness_success(tmp_path):
 t=Transport();r=coordinator(tmp_path,t,policy_gate=lambda cfg,mode:{'allowed':False,'reason':'rights unverified'})
 x=r.run(config(),run_id='policy:1',adapter=record);assert x['status']=='blocked' and t.calls==0
 assert x['resource']['requests']==0

def test_unattended_storage_and_checkpoint_required_before_network(tmp_path):
 t=Transport();r=coordinator(tmp_path,t,storage_gate=lambda:dict(storage(),unattended_access_verified=False));assert r.run(config(),run_id='storage:1',adapter=record)['status']=='blocked';assert t.calls==0
 p=tmp_path/'second';t=Transport();r=coordinator(p,t,checkpoint=lambda p:{'verified':False});x=r.run(config(),run_id='cp:1',adapter=record)
 assert x['status']=='blocked' and t.calls==0 and x['resource']['requests']==1

def test_actual_success_dedup_and_restart_unique_run(tmp_path):
 t=Transport();r=coordinator(tmp_path,t);first=r.run(config(),run_id='a',adapter=record)
 assert first['status']=='success' and first['changed_observations']==1
 assert r.run(config(),run_id='a',adapter=record)['status']=='duplicate_run_skipped' and t.calls==1
 second=r.run(config(),run_id='b',adapter=record);assert second['changed_observations']==0 and t.calls==2
 again=coordinator(tmp_path,t);assert again.run(config(),run_id='b',adapter=record)['status']=='duplicate_run_skipped'
 assert len(list((r.root/'archive/poll_receipts').glob('*.json')))==2

def test_persistent_daily_cap_includes_failed_and_retry_requests(tmp_path):
 t=Transport([Response(503),Response(200)]);r=coordinator(tmp_path,t,sleep=lambda d:None)
 cfg=config(max_requests_day=2,max_retries=1)
 assert r.run(cfg,run_id='retry',adapter=record)['status']=='success';assert t.calls==2
 x=coordinator(tmp_path,t).run(cfg,run_id='later',adapter=record);assert x['status']=='blocked' and t.calls==2

def test_429_defers_without_retry_and_cooldown_survives_restart(tmp_path):
 t=Transport([Response(429,headers={'Retry-After':'60'})]);r=coordinator(tmp_path,t)
 x=r.run(config(),run_id='limited',adapter=record);assert x['status']=='delayed' and t.calls==1
 x=coordinator(tmp_path,t).run(config(),run_id='next',adapter=record);assert x['status']=='delayed' and t.calls==1
 assert not (r.root/'archive/observations.sqlite').exists()

def test_byte_limit_stream_and_invalid_schema_cannot_succeed(tmp_path):
 t=Transport([Response(200,b'x'*1100,headers={})]);r=coordinator(tmp_path,t)
 x=r.run(config(),run_id='bytes',adapter=record);assert x['status']=='blocked' and x['resource']['charged_response_body_bytes']==1000
 p=tmp_path/'other';r=coordinator(p,Transport());x=r.run(config(),run_id='bad-schema',adapter=lambda p:{'bad':'schema'})
 assert x['status']=='temporarily_unavailable' and not (r.root/'archive/observations.sqlite').exists()

def test_missing_raw_retention_and_projected_capacity_block(tmp_path):
 t=Transport();r=coordinator(tmp_path,t,policy_gate=lambda cfg,mode:dict(policy(cfg,mode),raw_retention_allowed=False))
 assert r.run(config(),run_id='raw-denied',adapter=record)['status']=='blocked' and t.calls==0
 r=coordinator(tmp_path/'small',t);x=r.run(config(max_storage_bytes=1),run_id='capacity',adapter=record)
 assert x['status']=='blocked' and t.calls==0

def test_manual_local_pilot_is_explicit_and_never_claims_activation(tmp_path):
 t=Transport();r=coordinator(tmp_path,t,storage_gate=lambda:dict(storage(),ready=False,durable=False,unattended_access_verified=False))
 assert r.run(config(),run_id='not-explicit',adapter=record,mode='bounded_manual')['status']=='blocked'
 x=r.run(config(allow_local_manual_pilot=True),run_id='manual',adapter=record,mode='bounded_manual')
 assert x['status']=='success' and x['activation_claimed'] is False

def test_checkpoint_failure_after_observation_does_not_report_success(tmp_path):
 calls=[]
 def cp(root):
  calls.append(1);return {'verified':len(calls)==1}
 r=coordinator(tmp_path,checkpoint=cp);x=r.run(config(),run_id='lost-backup',adapter=record)
 assert x['status']=='blocked' and (r.root/'archive/observations.sqlite').exists()
 assert 'final_checkpoint_warning' in x

def test_reservation_is_checkpointed_before_network_and_not_refunded_after_crash(tmp_path):
 calls=[]
 t=Transport()
 def cp(root):
  with sqlite3.connect(root/'control.sqlite') as c:charged=c.execute('SELECT SUM(requests),SUM(charged_bytes) FROM runs').fetchone()
  calls.append((t.calls,charged));return {'verified':True}
 r=coordinator(tmp_path,t,checkpoint=cp);assert r.run(config(),run_id='before-network',adapter=record)['status']=='success'
 assert calls[0]==(0,(1,1000))
 r.ledger.start('crashed','fixture',datetime.now(timezone.utc).isoformat());r.ledger.reserve('crashed','fixture',datetime.now(timezone.utc).isoformat(),1000,config(),5)
 assert r.recover_interrupted('crashed');assert r.ledger.summary('crashed')['charged_response_body_bytes']==1000
 assert r.run(config(),run_id='crashed',adapter=record)['status']=='duplicate_run_skipped'

def test_foreign_database_untouched_and_retryafter_dates(tmp_path):
 p=tmp_path/'foreign.sqlite'
 with sqlite3.connect(p) as c:c.execute('CREATE TABLE foreign_data(x)')
 before=hashlib.sha256(p.read_bytes()).hexdigest()
 with pytest.raises(Blocked,match='foreign'):Ledger(p)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==before
 now=datetime.now(timezone.utc);assert retry_at('5',now)>=now+timedelta(seconds=5)
 assert retry_at('bad',now)==now+timedelta(minutes=5)

def worker(approved,root,q):
 try:
  r=Coordinator(root,approved_root=approved,policy_gate=policy,storage_gate=storage,checkpoint=lambda p:{'verified':True},fixture=True,transport=Transport())
  q.put(r.run(config(),run_id='same-window',adapter=record)['status'])
 except Exception as e:q.put(type(e).__name__+':'+str(e))
def test_real_concurrent_processes_issue_one_logical_run(tmp_path):
 ctx=multiprocessing.get_context('spawn');q=ctx.Queue();approved=tmp_path/'approved';root=approved/'runner';jobs=[ctx.Process(target=worker,args=(approved,root,q)) for _ in range(4)]
 for j in jobs:j.start()
 for j in jobs:j.join(20);assert j.exitcode==0
 results=[q.get(timeout=2) for _ in jobs];assert results.count('success')==1,results
 assert set(results)<={'success','duplicate_run_skipped','duplicate_or_concurrent_skipped'}

def test_compressed_response_safely_blocks_before_json_adapter(tmp_path):
 t=Transport([Response(200,b'not-json',headers={'Content-Encoding':'gzip','Content-Length':'8'})]);r=coordinator(tmp_path,t)
 called=[];x=r.run(config(),run_id='gzip',adapter=lambda payload:called.append(payload))
 assert x['status']=='temporarily_unavailable' and not called
 assert 'encoded range bytes unsupported' in x['reason'] and x['resource']['requests']==1

def test_real_response_raw_reader_stops_at_declared_application_byte_ceiling(tmp_path):
 import io
 class Realish(Response):
  def __init__(self):
   super().__init__(200,headers={'Content-Length':'999'});self.raw=io.BytesIO(b'x'*2000)
 t=Transport([Realish()]);r=coordinator(tmp_path,t)
 x=r.run(config(),run_id='bounded-raw',adapter=record)
 assert x['status']=='blocked';assert t.responses[0].raw.tell()==1000
 assert x['resource']['received_response_body_bytes']==1000

def test_304_validated_cache_is_recorded_as_304_without_semantic_changes(tmp_path):
 t=Transport([Response(),Response(304,b'',headers={})]);r=coordinator(tmp_path,t)
 assert r.run(config(),run_id='initial',adapter=record)['status']=='success'
 x=r.run(config(),run_id='checked',adapter=record)
 assert x['status']=='success' and x['http_status']==304 and x['validated_cache_confirmation']
 assert x['changed_observations']==0
 receipts=[json.loads(p.read_text()) for p in (r.root/'archive/poll_receipts').glob('*.json')]
 assert sorted(p['http_status'] for p in receipts)==[200,304]

def test_retry_after_never_shortens_stricter_source_interval(tmp_path):
 now=datetime.now(timezone.utc);r=coordinator(tmp_path)
 r.ledger.defer('fixture',(now+timedelta(hours=12)).isoformat(),'minimum_source_interval')
 r.ledger.defer('fixture',(now+timedelta(minutes=1)).isoformat(),'HTTP429_retry_after')
 assert datetime.fromisoformat(r.ledger.cooldown('fixture')[0])==now+timedelta(hours=12)

def test_health_integration_retains_success_after_failed_poll(tmp_path):
 from research.phase2e_20261217.health import HealthStore
 h=HealthStore(tmp_path/'health.sqlite',mode='fixture');h.configure_collector('fixture',enabled=True,review_status='approved',sport='NFL')
 t=Transport([Response(),Response(429,headers={'Retry-After':'60'})]);r=coordinator(tmp_path,t,health=h)
 assert r.run(config(),run_id='health-success',adapter=record)['status']=='success'
 before=h.snapshot()['collectors'][0]['last_success_at']
 assert r.run(config(),run_id='health-failure',adapter=record)['status']=='delayed'
 after=h.snapshot()['collectors'][0];assert after['last_success_at']==before and after['last_http_status']==429

def test_normalized_rows_and_bytes_are_capped_before_observation_write(tmp_path):
 r=coordinator(tmp_path);x=r.run(config(max_normalized_records=1),run_id='too-many',adapter=lambda payload:record(payload)*2)
 assert x['status']=='blocked' and 'row/byte ceiling' in x['reason']
 assert not (r.root/'archive/observations.sqlite').exists()

def test_hard_deadline_interrupts_isolated_main_thread_and_restores_alarm():
 import signal
 from research.phase2e_20261217.runner import wall_timeout,LimitReached
 previous=signal.getsignal(signal.SIGALRM)
 with pytest.raises(LimitReached,match='hard execution'):
  with wall_timeout(.02):time.sleep(.2)
 assert signal.getitimer(signal.ITIMER_REAL)[0]==0 and signal.getsignal(signal.SIGALRM)==previous

def test_approved_metadata_adapter_never_follows_or_normalizes_asset_urls():
 from research.phase2e_20261217.runner import nflverse_metadata_records
 p={'id':1,'tag_name':'player_stats','published_at':'2020-01-01T00:00:00Z','assets':[{'name':'stats.csv','size':10,'updated_at':'2026-01-01T00:00:00Z','digest':None,'browser_download_url':'https://forbidden.example/raw'}],'author':{'login':'not-retained'}}
 out=nflverse_metadata_records(json.dumps(p).encode());assert len(out)==1 and out[0]['publication_time'] is None
 assert 'nflverse-data contributors' in out[0]['feature_value']['attribution']
 assert 'browser_download_url' not in out[0]['feature_value'] and 'author' not in out[0]['feature_value']

def test_real_reviewed_policy_registry_integrates_without_unapproved_followups(tmp_path):
 from research.phase2e_20261217.policy import SourceApprovalRegistry
 from research.phase2e_20261217.runner import nflverse_metadata_records
 p={'id':1,'tag_name':'player_stats','assets':[]};t=Transport([Response(payload=json.dumps(p).encode())])
 cfg=config(collector_id='nflverse-metadata',source_id='nflverse_release_metadata',url='https://api.github.com/repos/nflverse/nflverse-data/releases/tags/player_stats',fields=['release_id','tag_name','asset_count','attribution'],max_requests_day=2,interval_seconds=43200,max_requests_day_global=2,shared_request_budget_key='nflverse_metadata_pilot')
 r=coordinator(tmp_path,t,policy_gate=SourceApprovalRegistry().gate)
 first=r.run(cfg,run_id='reviewed-policy-1',adapter=nflverse_metadata_records)
 assert first['status']=='success' and first['attribution']
 second=r.run(cfg,run_id='reviewed-policy-2',adapter=nflverse_metadata_records)
 assert second['status']=='delayed' and t.calls==1

def test_third_final_checkpoint_failure_is_degraded_and_does_not_update_health_success(tmp_path):
 from research.phase2e_20261217.health import HealthStore
 h=HealthStore(tmp_path/'health.sqlite',mode='fixture');h.configure_collector('fixture',enabled=True,review_status='approved')
 calls=[]
 def cp(root):calls.append(1);return {'verified':len(calls)!=3}
 r=coordinator(tmp_path,checkpoint=cp,health=h);x=r.run(config(),run_id='third-checkpoint',adapter=record)
 assert x['status']=='degraded_storage' and x['final_run_checkpoint_verified'] is False
 assert h.snapshot()['collectors'][0]['last_success_at'] is None
 assert (r.root/'archive/observations.sqlite').exists()

def test_checkpoint_elapsed_deadline_is_rechecked_before_transport(tmp_path):
 state={'t':0};t=Transport()
 def cp(root):state['t']=20;return {'verified':True}
 r=coordinator(tmp_path,t,checkpoint=cp,monotonic=lambda:state['t'])
 x=r.run(config(),run_id='slow-checkpoint',adapter=record)
 assert x['status']=='blocked' and t.calls==0

def test_actual_automated_mode_refuses_fresh_ephemeral_state_even_when_storage_generic_ready(tmp_path):
 root=tmp_path/'approved'/'runner'
 r=Coordinator(root,approved_root=tmp_path/'approved',policy_gate=policy,storage_gate=storage,checkpoint=lambda p:{'verified':True})
 x=r.run(config(),run_id='no-restore-proof',adapter=record)
 assert x['status']=='blocked' and 'ephemeral reset' in x['reason'] and x['resource']['requests']==0

def test_distinct_reviewed_metadata_routes_share_existing_global_budget_without_reset(tmp_path):
 def gate(cfg,mode):
  return dict(policy(cfg,mode),max_requests_day=1 if cfg['source_id']=='repo' else 2,shared_request_budget_key='nflverse_metadata_pilot',shared_max_requests_day=2)
 t=Transport();r=coordinator(tmp_path,t,policy_gate=gate)
 # Old release request consumes the pre-existing '*' counter without a newkey.
 first=r.run(config(source_id='release',max_requests_day=2),run_id='release:old',adapter=record)
 assert first['status']=='success'
 cfg=config(source_id='repo',max_requests_day=1,max_requests_day_global=2,shared_max_requests_day=2,shared_request_budget_key='nflverse_metadata_pilot')
 second=r.run(cfg,run_id='repository:fallback',adapter=record)
 assert second['status']=='success' and t.calls==2
 third=r.run(config(source_id='other',max_requests_day=1,max_requests_day_global=2,shared_max_requests_day=2,shared_request_budget_key='nflverse_metadata_pilot'),run_id='third:denied',adapter=record)
 assert third['status']=='blocked' and t.calls==2
 with r.ledger.connect() as db:
  rows=dict(db.execute("SELECT bucket,requests FROM daily WHERE day=?",(datetime.now(timezone.utc).date().isoformat(),)).fetchall())
 assert rows['*']==2 and rows['source:release']==1 and rows['source:repo']==1

def test_global_budget_increase_rejects_unapproved_or_mismatched_shared_scope(tmp_path):
 t=Transport();r=coordinator(tmp_path,t)
 cfg=config(max_requests_day=1,max_requests_day_global=2,shared_request_budget_key='invented')
 assert r.run(cfg,run_id='no-approved-global',adapter=record)['status']=='blocked' and t.calls==0
 def shared(cfg,mode):return dict(policy(cfg,mode),shared_request_budget_key='approved',shared_max_requests_day=2)
 r=coordinator(tmp_path/'scoped',t,policy_gate=shared)
 cfg=config(max_requests_day=1,max_requests_day_global=2,shared_max_requests_day=2,shared_request_budget_key='wrong')
 assert r.run(cfg,run_id='wrong-scope',adapter=record)['status']=='blocked' and t.calls==0
 cfg['shared_request_budget_key']='approved';cfg['max_requests_day_global']=3
 assert r.run(cfg,run_id='raised-cap',adapter=record)['status']=='blocked' and t.calls==0

def test_repository_metadata_wrapper_is_distinct_and_does_not_claim_release_freshness():
 from research.phase2e_20261217.runner import nflverse_repository_metadata_records
 value={'id':123,'full_name':'nflverse/nflverse-data','name':'nflverse-data','private':False,'visibility':'public','default_branch':'master','archived':False,'updated_at':'2026-01-01T00:00:00Z','pushed_at':'2026-01-01T00:00:00Z','license':{'spdx_id':'CC-BY-4.0'}}
 rows=nflverse_repository_metadata_records(json.dumps(value).encode())
 assert len(rows)==1 and rows[0]['feature_id']=='publisher_repository_metadata'
 assert rows[0]['publication_time'] is None and 'asset_updated_at' not in rows[0]['feature_value']
 assert rows[0]['feature_value']['attribution']
