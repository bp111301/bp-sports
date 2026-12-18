"""One DISTINCT publisher-repository metadata pilot on the already restored ledger.

The oversized release route is never retried. No fresh quota database, schedule,
asset download, model output or credential export is created.
"""
from pathlib import Path
from datetime import datetime,timezone
import argparse,json,sqlite3
from .runner import Coordinator,nflverse_repository_metadata_records
from .policy import SourceApprovalRegistry
from .storage import EncryptedSnapshotStore
from .storage_git import publish_checkpoint,retrieve_checkpoint
from .health import HealthStore,owner_summary
ROOT=Path(__file__).resolve().parents[2]
SOURCE='nflverse_repository_metadata'
def config():
 row=SourceApprovalRegistry().sources[SOURCE]
 return {'collector_id':SOURCE,'source_id':SOURCE,'url':'https://api.github.com/repos/nflverse/nflverse-data','fields':row['allowed_retained_fields'],'private_storage':True,'retention_days':90,'interval_seconds':86400,'shared_request_budget_key':'nflverse_metadata_pilot','max_requests_day_global':2,'enabled':True,'max_requests_run':1,'max_requests_day':1,'max_bytes_run':65536,'max_bytes_day':2097152,'max_response_bytes':65536,'max_storage_bytes':33554432,'max_normalized_records':10,'max_normalized_bytes':16384,'max_seconds':180,'max_retries':0,'source_schema_version':'nflverse-repository-metadata-v1'}
def totals(control):
 with sqlite3.connect(f'file:{control}/control.sqlite?mode=ro',uri=True) as c:return [dict(zip(['day','bucket','requests','charged_bytes'],r)) for r in c.execute('SELECT day,bucket,requests,charged_bytes FROM daily ORDER BY day,bucket')]
def count(control):
 p=control/'archive/observations.sqlite'
 if not p.exists():return 0
 with sqlite3.connect(f'file:{p}?mode=ro',uri=True) as c:return c.execute('SELECT count(*) FROM observations').fetchone()[0]
def run(private_config,prior_root,namespace):
 private=json.loads(Path(private_config).read_text());prior_root=Path(prior_root).resolve();control=prior_root/'restored-collector'
 if not (control/'control.sqlite').is_file():raise ValueError('actual prior restored quota/control state required')
 ev=ROOT/'reports/bp_sports_2_0_phase2e/evidence/manual_pilot';out=ev/'repository_manual_v2.json'
 if out.exists():raise FileExistsError('do not repeat source request or overwrite evidence')
 before=totals(control)
 if sum(r['requests'] for r in before if r['bucket']=='*')<1:raise ValueError('earlier reserved request missing; refusing quota reset')
 store=EncryptedSnapshotStore(prior_root/'encrypted-checkpoints',private['local_key_path'],max_bytes=8388608,max_file_bytes=2097152)
 previous=[store.latest()];checkpoints=[]
 def checkpoint(root):
  s=store.snapshot(root,expected_previous=store.latest())
  p=publish_checkpoint(store,repository=private['repository'],branch=private['branch'],worktree=prior_root/'private-transport',namespace=namespace,classification='approved_non_sensitive_metadata',expected_remote_snapshot=previous[0],max_transport_bytes=8388608)
  previous[0]=p['snapshot_id'];checkpoints.append({'snapshot_id':s['snapshot_id'],'transport_bytes':p['transport_bytes'],'remote_commit':p['remote_commit'],'private_verified':p['remote_private_verified'],'git_commit_created':p['git_commit_created']})
  return {'verified':p['remote_private_verified'] and p['snapshot_id']==s['snapshot_id']}
 health=HealthStore(control/'health.sqlite',mode='operational');health.configure_collector(SOURCE,enabled=True,review_status='approved',activated=False,fresh_after_seconds=86400,stale_after_seconds=172800,sport='NFL')
 gate=store.activation_gate({'remote_private_verified':True,'remote_restore_verified':True,'restore_verified':True,'free_or_cost_capped':True,'unattended_access_verified':False,'durable_key_custody_verified':False,'runtime_state_restored':True})
 gate['reason']='Actual private restored ledger; bounded existing-runtime/manual API+ordinary Git pilot only. No Actions/LFS/purchase; unattended budget/access/key custody unverified.'
 c=Coordinator(control,policy_gate=SourceApprovalRegistry().gate,storage_gate=lambda:gate,checkpoint=checkpoint,health=health)
 run_id='nflverse-repository-manual-recovery-v2';start=datetime.now(timezone.utc).isoformat();old_count=count(control)
 result=c.run(config(),run_id=run_id,adapter=nflverse_repository_metadata_records,mode='bounded_manual');checkpoint(control)
 restored=retrieve_checkpoint(repository=private['repository'],branch=private['branch'],worktree=prior_root/'recovery-private-readback',namespace=namespace,local_store=prior_root/'recovery-independent-store',key_file=private['local_key_path'],restore_destination=prior_root/'recovery-restored-collector',max_transport_bytes=8388608)
 dest=Path(restored['destination']);new_count=count(control)
 if count(dest)!=new_count:raise ValueError('restored observation mismatch')
 duplicate=Coordinator(dest,policy_gate=SourceApprovalRegistry().gate,storage_gate=lambda:gate).run(config(),run_id=run_id,adapter=nflverse_repository_metadata_records,mode='bounded_manual')
 if duplicate['status']!='duplicate_run_skipped':raise ValueError('restored run idempotency failed')
 report=health.snapshot()
 value={'verification_class':'real DISTINCT publisher repository availability metadata on SAME private-restored quota ledger; no automated schedule or sports-data capture','started_at':start,'finished_at':datetime.now(timezone.utc).isoformat(),'source_id':SOURCE,'endpoint':config()['url'],'scope':'Repository activity/availability only, not release/asset freshness or NFL player/game observations','result':result,'prior_daily_ledger':before,'after_daily_ledger':totals(control),'prior_request_reservation_preserved':True,'prior_release_route_retried':False,'new_semantic_observations':new_count-old_count,'total_observations':new_count,'private_restore_verified':restored['verified'] and restored['remote_restore_verified'],'restored_logical_duplicate':duplicate,'checkpoints':checkpoints,'resource_caps':config(),'health':report,'automatic_collectors':0,'source_assets_downloaded':0,'github_actions_minutes':0,'model_predictions_created':0,'publication_time_invented':False,'source_request_counter_excludes_private_git_operations':True,'multi_day_continuous_reliability_claimed':False}
 def safe(x):
  if isinstance(x,dict):return {k:safe(v) for k,v in x.items()}
  if isinstance(x,list):return [safe(v) for v in x]
  if isinstance(x,str):return x.replace(private['repository'],'[private repository]').replace(private['local_key_path'],'[local key path]')
  return x
 value=safe(value)
 with out.open('x') as f:json.dump(value,f,indent=2,allow_nan=False);f.write('\n')
 (ev/'owner_health_v2.md').write_text(owner_summary(report))
 print(json.dumps({'status':result['status'],'new_semantic_observations':value['new_semantic_observations'],'private_restore_verified':value['private_restore_verified'],'previous_quota_preserved':True,'actual_source_requests_this_run':result.get('resource',{}).get('requests'),'automatic_collectors':0,'source_assets_downloaded':0},indent=2))
 return value
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bounded-manual',required=True,action='store_true');p.add_argument('--private-config',type=Path,required=True);p.add_argument('--prior-pilot-root',type=Path,required=True);p.add_argument('--namespace',required=True);a=p.parse_args();run(a.private_config,a.prior_pilot_root,a.namespace)
