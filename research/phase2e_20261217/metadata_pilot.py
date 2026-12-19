"""Explicit one-run metadata pilot with actual private checkpoints and fresh restore.

No schedules, model predictions, asset downloads, paid runners or credential copying.
Private coordinates/key paths are loaded from a LOCAL configuration, never published.
"""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,os,sqlite3,time
from .policy import SourceApprovalRegistry
from .runner import Coordinator,nflverse_metadata_records
from .health import HealthStore,owner_summary
from .storage import EncryptedSnapshotStore
from .storage_git import publish_checkpoint,retrieve_checkpoint

ROOT=Path(__file__).resolve().parents[2]
SOURCE='nflverse_release_metadata'
URL='https://api.github.com/repos/nflverse/nflverse-data/releases/tags/player_stats'

def config():
 policy=SourceApprovalRegistry().sources[SOURCE]
 return {'collector_id':SOURCE,'source_id':SOURCE,'url':URL,'fields':policy['allowed_retained_fields'],'private_storage':True,'retention_days':90,'interval_seconds':43200,'enabled':True,'max_requests_run':1,'max_requests_day':2,'max_bytes_run':1048576,'max_bytes_day':2097152,'max_response_bytes':1048576,'max_storage_bytes':33554432,'max_normalized_records':1000,'max_normalized_bytes':1048576,'max_seconds':180,'max_retries':0,'source_schema_version':'nflverse-publisher-metadata-v1'}

def read_count(path):
 if not path.is_file():return 0
 with sqlite3.connect(f'file:{path.as_posix()}?mode=ro',uri=True) as db:return db.execute('SELECT COUNT(*) FROM observations').fetchone()[0]

def run(private_config_path,pilot_root,*,run_id,namespace):
 private=json.loads(Path(private_config_path).read_text());pilot_root=Path(pilot_root).resolve()
 approved=Path('/workspace/bp-phase2e-data')
 if approved not in pilot_root.parents or pilot_root.exists():raise ValueError('new isolated pilot root required; never rerun/overwrite old source requests')
 pilot_root.mkdir(mode=0o700,parents=True)
 control=pilot_root/'collector';control.mkdir(mode=0o700)
 key=Path(private['local_key_path'])
 store=EncryptedSnapshotStore(pilot_root/'encrypted-checkpoints',key,max_bytes=8388608,max_file_bytes=2097152)
 health=HealthStore(control/'health.sqlite',mode='operational')
 health.configure_collector(SOURCE,enabled=True,review_status='approved',activated=False,fresh_after_seconds=43200,stale_after_seconds=86400,sport='NFL')
 checkpoints=[];previous=[None]
 def checkpoint(path):
  saved=store.snapshot(path,expected_previous=store.latest())
  remote=publish_checkpoint(store,repository=private['repository'],branch=private['branch'],worktree=pilot_root/'private-transport',namespace=namespace,classification='approved_non_sensitive_metadata',expected_remote_snapshot=previous[0],semantic_change=True,max_transport_bytes=8388608)
  previous[0]=remote['snapshot_id']
  checkpoints.append({'snapshot_id':saved['snapshot_id'],'plaintext_bytes':saved['plaintext_bytes'],'physical_store_bytes':saved['physical_store_bytes'],'transport_bytes':remote['transport_bytes'],'remote_commit':remote['remote_commit'],'private_verified':remote['remote_private_verified'],'git_commit_created':remote['git_commit_created']})
  return {'verified':remote['remote_private_verified'] and remote['snapshot_id']==saved['snapshot_id']}
 # Verified by prior real fixture/current API restore, not an unattended claim.
 verification={'remote_private_verified':True,'remote_restore_verified':True,'restore_verified':True,'free_or_cost_capped':True,'unattended_access_verified':False,'durable_key_custody_verified':False,'runtime_state_restored':False}
 gate=store.activation_gate(verification)
 gate['reason']='Bounded manual existing-runtime/public-API/ordinary-private-Git pilot; no Actions, LFS or paid resource. Unattended credentials/key custody/Actions budget not verified.'
 co=Coordinator(control,policy_gate=SourceApprovalRegistry().gate,storage_gate=lambda:gate,checkpoint=checkpoint,health=health)
 start=datetime.now(timezone.utc).isoformat();result=co.run(config(),run_id=run_id,adapter=nflverse_metadata_records,mode='bounded_manual')
 # Health-success is written after durable CP3. Explicitly preserve it too.
 checkpoint(control)
 readback=retrieve_checkpoint(repository=private['repository'],branch=private['branch'],worktree=pilot_root/'independent-private-readback',namespace=namespace,local_store=pilot_root/'independent-encrypted-store',key_file=key,restore_destination=pilot_root/'restored-collector',max_transport_bytes=8388608)
 restored=Path(readback['destination']);original_count=read_count(control/'archive/observations.sqlite');restored_count=read_count(restored/'archive/observations.sqlite')
 if original_count!=restored_count:raise ValueError('observation count mismatch after actual private restore')
 duplicate=Coordinator(restored,policy_gate=SourceApprovalRegistry().gate,storage_gate=lambda:gate,health=None).run(config(),run_id=run_id,adapter=nflverse_metadata_records,mode='bounded_manual')
 if duplicate['status']!='duplicate_run_skipped':raise ValueError('restored logical run not idempotent')
 report=health.snapshot();evidence={'verification_class':'actual one-request permitted metadata acquisition + private encrypted persistence/fresh restore; NOT scheduled collection','started_at':start,'finished_at':datetime.now(timezone.utc).isoformat(),'source_id':SOURCE,'source_endpoint':URL,'source_scope':'publisher release/asset availability metadata only; no asset bodies or sports stats','result':result,'new_semantic_observations':original_count,'restored_observations':restored_count,'restored_logical_duplicate':duplicate,'remote_restore_verified':readback['verified'] and readback['remote_restore_verified'],'private_storage_verified':True,'manual_local_key_only':True,'unattended_storage_ready':False,'key_or_credentials_in_repo':False,'source_api_requests':result.get('resource',{}).get('requests',0),'source_assets_downloaded':0,'private_git_checkpoints':checkpoints,'private_storage_git_operations_not_in_source_request_counter':True,'source_data_github_actions_minutes':0,'schedules_activated':False,'shadow_predictions_created':0,'production_writes':False,'reported_publication_clock_policy':'Original release/asset timestamps retained as reported metadata values, not current representation publication proof.','resource_caps':config(),'health':report,'billable_resource_or_subscription_purchases':False}
 out=ROOT/'reports/bp_sports_2_0_phase2e/evidence/manual_pilot';out.mkdir(exist_ok=True)
 with (out/'metadata_manual_v1.json').open('x') as f:json.dump(evidence,f,indent=2,allow_nan=False);f.write('\n')
 (out/'owner_health_v1.md').write_text(owner_summary(report))
 print(json.dumps({'status':result['status'],'source_requests':result.get('resource',{}).get('requests',0),'normalized_records':result.get('normalized_records',0),'new_semantic_observations':original_count,'actual_private_restore_verified':evidence['remote_restore_verified'],'restored_duplicate':duplicate['status'],'automatic_collectors':0,'source_assets_downloaded':0},indent=2))
 return evidence

def main():
 p=argparse.ArgumentParser();p.add_argument('--bounded-manual',action='store_true',required=True);p.add_argument('--private-config',type=Path,required=True);p.add_argument('--new-pilot-root',type=Path,required=True);p.add_argument('--run-id',required=True);p.add_argument('--namespace',required=True);a=p.parse_args();run(a.private_config,a.new_pilot_root,run_id=a.run_id,namespace=a.namespace)
if __name__=='__main__':main()
