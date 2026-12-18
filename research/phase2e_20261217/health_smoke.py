"""Local fixture health transitions and read-only prior source-receipt inspection."""
from pathlib import Path
from datetime import datetime,timedelta,timezone
import hashlib,json,sqlite3
from .health import HealthStore,health_report,owner_summary
ROOT=Path(__file__).resolve().parents[2];E=ROOT/'reports/bp_sports_2_0_phase2e/evidence/health';LOCAL=Path('/workspace/bp-phase2e-data/health')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x') as f:json.dump(obj,f,indent=2,allow_nan=False);f.write('\n')
def run():
 E.mkdir(parents=True,exist_ok=True);LOCAL.mkdir(parents=True,exist_ok=True)
 fixture=LOCAL/'fixture_v4/health.sqlite'
 if fixture.exists():raise FileExistsError('choose a new smoke version; no overwrites')
 clock=[datetime(2030,1,1,tzinfo=timezone.utc)]
 store=HealthStore(fixture,mode='fixture',clock=lambda:clock[0]);store.configure_collector('NHL-fixture',enabled=True,review_status='approved',fresh_after_seconds=60,stale_after_seconds=120,sport='NHL')
 store.record_attempt('NHL-fixture','fixture-1','success',http_status=200,records_seen=10,new_observations=10,resource={'requests':1,'response_body_bytes':100,'elapsed_seconds':.2},storage={'bytes_available':1000000,'write_succeeded':True})
 clock[0]+=timedelta(seconds=10);store.record_attempt('NHL-fixture','fixture-2','failure',http_status=503,reason='provider_unavailable');before=len(store.snapshot()['transitions'])
 clock[0]+=timedelta(seconds=10);store.record_attempt('NHL-fixture','fixture-3','failure',http_status=503,reason='provider_unavailable');assert len(store.snapshot()['transitions'])==before
 clock[0]+=timedelta(seconds=10);store.record_attempt('NHL-fixture','fixture-4','success',http_status=200,records_seen=10,new_observations=0)
 clock[0]+=timedelta(seconds=121);store.check_health();store.check_health();report=store.snapshot()
 write(E/'fixture_report_v4.json',report);(E/'fixture_owner_summary_v4.md').write_text(owner_summary(report))
 write(E/'fixture_validation_v4.json',{'classification':'synthetic health-state fixture, not real collection','database_path':str(fixture),'database_sha256':sha(fixture),'attempts':report['collectors'][0]['attempts'],'incident_transitions':len(report['transitions']),'unchanged_failure_incident_dedup':True,'final_state':report['collectors'][0]['state'],'automated_collectors':0,'external_notifications':0})
 # Existing actual source receipts are historical Phase2D evidence, not new polls.
 source=Path('/workspace/bp-phase2d-data/sources/v1/store');db=source/'observations.sqlite';before=sha(db)
 with sqlite3.connect(f'file:{db}?mode=ro',uri=True) as c:observations=[json.loads(r[0]) for r in c.execute('SELECT body FROM observations')]
 events=[];configs={};unconfirmed=[];receipts=[]
 for p in sorted((source/'poll_receipts').glob('*.json')):
  raw=p.read_bytes()
  if hashlib.sha256(raw).hexdigest()!=p.stem:raise ValueError('prior poll receipt tampered')
  r=json.loads(raw);cid=r['source_id'];count=r['normalized_record_count'];payload=r.get('payload');h=payload.get('sha256') if payload else None
  matching=[o for o in observations if o['source_id']==cid and o['raw_payload_hash']==h]
  persisted=(count==0 or len(matching)>=count)
  valid=(200<=r['http_status']<300 and payload is not None and r['normalization_status']=='validated' and not r.get('failure_reason'))
  if valid and not persisted:unconfirmed.append({'source_id':cid,'receipt_sha256':p.stem,'reason':'receipt proves normalization, not complete semantic persistence; unchanged states may retain earlier raw receipt'})
  outcome='success' if valid and persisted else 'blocked' if r['normalization_status']=='blocked' or valid else 'delayed' if r['http_status']==429 else 'failure'
  events.append({'collector_id':cid,'attempt_id':p.stem,'at':r['first_observed_time'],'received_at':r['first_observed_time'],'outcome':outcome,'reason':r.get('normalization_error') or r.get('failure_reason') or (None if persisted else 'semantic_persistence_not_confirmed'),'http_status':r['http_status'],'records_seen':count,'new_observations':0,'schema_changed':r['normalization_status']=='blocked','classification':'actual_phase2d_archive_receipt_readback'})
  configs[cid]={'collector_id':cid,'enabled':False,'activated':False,'review_status':'under_review','fresh_after_seconds':3600,'stale_after_seconds':21600,'classification':'actual_phase2d_archive_receipt_readback'};receipts.append({'path':str(p),'sha256':p.stem})
 current=datetime.now(timezone.utc).isoformat();actual=health_report(events,current,configs);actual['verification_class']='Read-only actual Phase2D archive receipt/semantic persistence inspection. Zero new requests, polls or activation in this smoke.'
 write(E/'actual_archive_report_v4.json',actual);(E/'actual_archive_owner_summary_v4.md').write_text(owner_summary(actual));assert sha(db)==before
 write(E/'actual_archive_validation_v4.json',{'executed_at':current,'actual_source_receipts_inspected':len(events),'existing_semantic_observations':len(observations),'archive_database_path':str(db),'archive_database_sha256':before,'archive_bytes_unchanged':True,'new_network_requests':0,'new_observations':0,'automatic_collectors':0,'continuous_reliability_claimed':False,'unconfirmed_complete_semantic_persistence':unconfirmed,'receipts':receipts,'health_code_sha256':sha(ROOT/'research/phase2e_20261217/health.py')})
 print(json.dumps({'fixture_attempts':report['collectors'][0]['attempts'],'real_archive_receipts':len(events),'existing_observations':len(observations),'new_network_requests':0,'activated_collectors':0,'unconfirmed_persistence_receipts':len(unconfirmed)},indent=2))
if __name__=='__main__':run()
