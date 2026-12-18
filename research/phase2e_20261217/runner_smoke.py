"""Synthetic coordinator/archive/encrypted-restore/health integration; zero network."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import hashlib,json
from research.phase2e_20261217.runner import Coordinator
from research.phase2e_20261217.health import HealthStore
from research.phase2e_20261217.storage import EncryptedSnapshotStore,create_key

ROOT=Path(__file__).resolve().parents[2]
class Response:
 def __init__(self,status):self.status_code=status;self.headers={'Content-Length':'11'} if status==200 else {'Retry-After':'60'}
 def iter_content(self,**kw):yield b'{"value":1}'
 def close(self):pass
class Transport:
 def __init__(self):self.calls=0
 def get(self,url,**kw):self.calls+=1;return Response(429 if self.calls==3 else 200)
def records(payload):
 v=json.loads(payload)['value']
 return [{'canonical_entity_id':'NFL:fixture:1','provider_entity_id':'1','feature_id':'fixture_value','feature_value':v,'event_time':None,'effective_time':None,'publication_time':None,'revision_time':None,'source_version':'SYNTHETIC-FIXTURE','data_quality_status':'limited','identity_validation_status':'verified','missingness_reason':None,'transformation_version':'fixture-v1','evidence_class':'verified_point_in_time','event_id':None,'publication_evidence':None,'reconstruction_basis':None,'data_kind':'announcement','sport':'NFL'}]
def main():
 data=Path('/workspace/bp-phase2e-data/runner_fixture_v1')
 if data.exists():raise FileExistsError('choose new fixture output version')
 data.mkdir(mode=0o700,parents=True);create_key(data/'key.key')
 store=EncryptedSnapshotStore(data/'encrypted',data/'key.key',approved_root=data,max_bytes=5_000_000,max_file_bytes=1_000_000)
 health=HealthStore(data/'control/health.sqlite',mode='fixture');health.configure_collector('fixture',enabled=True,review_status='approved',sport='NFL')
 callbacks=[]
 def checkpoint(root):
  cp=store.snapshot(root);proof=store.restore(cp['snapshot_id'],data/('checkpoint-proof-'+str(len(callbacks))))
  callbacks.append({'snapshot_id':cp['snapshot_id'],'verified':proof['verified'],'new_objects':cp['new_objects']});return proof
 policy=lambda cfg,mode:{'allowed':True,'retain_raw_allowed':True,'max_requests_day':3,'min_interval_seconds':0,'status':'synthetic_fixture_approval_not_source_permission'}
 gate=lambda:{'ready':True,'private':True,'durable':True,'restore_verified':True,'free_or_cost_capped':True,'unattended_access_verified':True}
 t=Transport();runner=Coordinator(data/'control',policy_gate=policy,storage_gate=gate,checkpoint=checkpoint,health=health,approved_root=data,fixture=True,transport=t)
 cfg={'collector_id':'fixture','source_id':'fixture','url':'https://fixture.invalid/data','enabled':True,'fields':['fixture_value'],'private_storage':True,'retention_days':1,'max_requests_run':1,'max_requests_day':3,'max_bytes_run':1000,'max_bytes_day':3000,'max_response_bytes':1000,'max_storage_bytes':10_000_000,'max_seconds':10,'max_retries':0}
 results=[runner.run(cfg,run_id='fixture:first',adapter=records)]
 results.append(runner.run(cfg,run_id='fixture:first',adapter=records))
 results.append(runner.run(cfg,run_id='fixture:unchanged',adapter=records));before=health.snapshot()['collectors'][0]['last_success_at']
 results.append(runner.run(cfg,run_id='fixture:429',adapter=records));after=health.snapshot()['collectors'][0]['last_success_at']
 assert before==after and t.calls==3
 final=store.snapshot(data/'control');restored=data/'restarted';proof=store.restore(final['snapshot_id'],restored)
 restored_runner=Coordinator(restored,policy_gate=policy,storage_gate=gate,checkpoint=lambda p:{'verified':True},approved_root=data,fixture=True,transport=t,clock=lambda:datetime.now(timezone.utc)+timedelta(minutes=2))
 duplicate=restored_runner.run(cfg,run_id='fixture:first',adapter=records)
 blocked=restored_runner.run(cfg,run_id='fixture:after-restart',adapter=records)
 assert duplicate['status']=='duplicate_run_skipped' and blocked['status']=='blocked' and t.calls==3
 with __import__('sqlite3').connect(restored/'archive/observations.sqlite') as db:count=db.execute('SELECT COUNT(*) FROM observations').fetchone()[0]
 assert count==1
 result={'classification':'synthetic_fixture_with_real_local_encryption_backup_restore','executed_at':datetime.now(timezone.utc).isoformat(),'network_requests':0,'fake_http_calls':t.calls,'real_current_source_observations':0,'automated_collectors_activated':0,'statuses':[r['status'] for r in results],'first_semantic_observations':results[0]['changed_observations'],'unchanged_semantic_observations':results[2]['changed_observations'],'last_success_preserved_after_429':before==after,'checkpoint_restore_proofs':callbacks,'final_restore_verified':proof['verified'],'restored_semantic_observations':count,'restart_duplicate_status':duplicate['status'],'restart_daily_quota_status':blocked['status'],'health':health.snapshot(),'local_encrypted_store_bytes':store.used_bytes(),'private_remote_storage_verified_by_this_smoke':False,'key_in_review_packet':False,'source_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'research/phase2e_20261217/runner.py',ROOT/'tests/test_phase2e_runner.py']}}
 out=ROOT/'reports/bp_sports_2_0_phase2e/evidence/operations';out.mkdir(parents=True,exist_ok=True)
 with (out/'runner_fixture_v1.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps({k:v for k,v in result.items() if k not in ['checkpoint_restore_proofs','health','source_hashes']},indent=2))
if __name__=='__main__':main()
