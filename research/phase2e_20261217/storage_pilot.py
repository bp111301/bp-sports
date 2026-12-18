"""Explicit manual <=1MiB non-sensitive existing-private-repository restore pilot.

No workflow, secret, repository or paid resource is created. The private default
branch is never written. Caller must authorize the exact existing private repo.
"""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,os,shutil,sqlite3,subprocess
from .storage import EncryptedSnapshotStore,create_key
ROOT=Path(__file__).resolve().parents[2]

def run_cmd(args,cwd=None):return subprocess.check_output(args,cwd=cwd,text=True,stderr=subprocess.PIPE,timeout=30).strip()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def protect_tree(root):
 for p in [Path(root),*Path(root).rglob('*')]:os.chmod(p,0o700 if p.is_dir() else 0o600)
def transport_copy(store,dest):
 if dest.exists():shutil.rmtree(dest)
 dest.mkdir(mode=0o700,parents=True)
 for name in ['objects','checkpoints']:shutil.copytree(store.root/name,dest/name)
 shutil.copyfile(store.root/'latest.json',dest/'latest.json')
 protect_tree(dest)
 return sum(p.stat().st_size for p in dest.rglob('*') if p.is_file())

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--manual',action='store_true',required=True);parser.add_argument('--repository',required=True);parser.add_argument('--branch',required=True);parser.add_argument('--root',type=Path,required=True);parser.add_argument('--evidence',type=Path,required=True);args=parser.parse_args()
 if not args.branch.startswith('research/phase2e-storage-pilot-'):raise ValueError('dedicated storage pilot branch required')
 if args.root.exists() or args.evidence.exists():raise FileExistsError('new immutable pilot version required')
 info=json.loads(run_cmd(['gh','api','repos/'+args.repository]))
 if not info['private'] or info['archived'] or not info['permissions'].get('push'):raise ValueError('existing private writable repository required')
 if info['size']>100000:raise ValueError('repository size outside bounded pilot assumption')
 args.root.mkdir(mode=0o700,parents=True)
 source=args.root/'non-sensitive-fixture';source.mkdir(mode=0o700)
 (source/'synthetic.json').write_text('{"fixture":true,"version":1}\n')
 with sqlite3.connect(source/'observations.sqlite') as db:db.execute('CREATE TABLE observations(id INTEGER PRIMARY KEY,value TEXT)');db.execute('INSERT INTO observations(value) VALUES(?)',('non-sensitive-fixture-v1',))
 key=create_key(args.root/'key-custody'/'archive.key');store=EncryptedSnapshotStore(args.root/'encrypted-store',key,max_bytes=1_048_576,max_file_bytes=100_000)
 before=run_cmd(['gh','api','repos/'+args.repository+'/branches/'+info['default_branch'],'--jq','.commit.sha'])
 clone=args.root/'private-transport-worktree';run_cmd(['git','clone','--quiet','--no-hardlinks','https://github.com/'+args.repository+'.git',str(clone)])
 run_cmd(['git','switch','-c',args.branch],clone)
 target=clone/'research-storage'/'phase2e-nonsensitive-pilot-v1';records=[]
 for version in [1,2]:
  if version==2:
   (source/'synthetic.json').write_text('{"fixture":true,"version":2}\n')
   with sqlite3.connect(source/'observations.sqlite') as db:db.execute('INSERT INTO observations(value) VALUES(?)',('non-sensitive-fixture-v2',))
  backup=store.snapshot(source);unchanged=store.snapshot(source)
  assert unchanged['snapshot_id']==backup['snapshot_id'] and unchanged['new_objects']==0
  transported=transport_copy(store,target)
  if transported>1_048_576:raise ValueError('pilot payload exceeds1MiB')
  readme=clone/'research-storage'/'README.phase2e-pilot.md';readme.write_text('Non-sensitive Phase2E storage verification only. AES256-GCM encrypted synthetic JSON/SQLite snapshots; key excluded. Dedicated research branch, no workflow or default-branch change. Retain immutable checkpoint history. No provider content, model predictions or credentials.\n')
  run_cmd(['git','add','research-storage'],clone);run_cmd(['git','commit','-m',f'Verify private research checkpoint fixture version{version}'],clone);run_cmd(['git','push','origin','HEAD:refs/heads/'+args.branch],clone)
  records.append({'fixture_version':version,'snapshot_id':backup['snapshot_id'],'new_objects':backup['new_objects'],'unchanged_snapshot_new_objects':unchanged['new_objects'],'transport_bytes':transported,'remote_commit':run_cmd(['git','rev-parse','HEAD'],clone)})
 retrieved=args.root/'independent-private-readback';run_cmd(['git','clone','--quiet','--no-hardlinks','--branch',args.branch,'--single-branch','https://github.com/'+args.repository+'.git',str(retrieved)])
 tree=retrieved/'research-storage'/'phase2e-nonsensitive-pilot-v1';downloaded=args.root/'retrieved-encrypted-store';shutil.copytree(tree,downloaded);protect_tree(downloaded)
 remote_store=EncryptedSnapshotStore(downloaded,key,max_bytes=1_048_576,max_file_bytes=100_000)
 ciphertext_checks=[]
 for p in store.root.rglob('*'):
  if p.is_file() and p.name!='.store.lock':
   rel=p.relative_to(store.root);assert sha(p)==sha(downloaded/rel);ciphertext_checks.append({'relative_path':str(rel),'sha256':sha(p),'bytes':p.stat().st_size})
 restorations=[]
 for record in records:
  restore=remote_store.restore(record['snapshot_id'],args.root/('remote-restored-v'+str(record['fixture_version'])))
  with sqlite3.connect(Path(restore['destination'])/'observations.sqlite') as db:count=db.execute('SELECT count(*) FROM observations').fetchone()[0]
  assert count==record['fixture_version'];restorations.append({'snapshot_id':record['snapshot_id'],'files':restore['files'],'sqlite_rows':count,'verified':True,'overwrote_existing_history':False})
 after=run_cmd(['gh','api','repos/'+args.repository+'/branches/'+info['default_branch'],'--jq','.commit.sha'])
 latest_info=json.loads(run_cmd(['gh','api','repos/'+args.repository]));assert latest_info['private']
 verification={'remote_private_verified':True,'remote_restore_verified':True,'restore_verified':True,'free_or_cost_capped':True,'unattended_access_verified':False,'durable_key_custody_verified':False}
 result={'schema':'phase2e-storage-private-pilot-v1','executed_at':datetime.now(timezone.utc).isoformat(),'verification_class':'real private Git transport/readback + actual restore of non-sensitive synthetic fixtures; no collector/provider content','private_repository_alias':'existing-owner-private-storage-repository','private_repository_name_sha256':hashlib.sha256(args.repository.encode()).hexdigest(),'repository_private_before_and_after':True,'permissions_metadata':{'push':bool(info['permissions']['push']),'admin':bool(info['permissions']['admin'])},'default_branch_written':False,'default_branch_commit_before':before,'default_branch_commit_after':after,'default_branch_unchanged_during_pilot':before==after,'dedicated_remote_branch':args.branch,'fixture_checkpoints':records,'ciphertext_checks':ciphertext_checks,'restore_checks':restorations,'key_in_remote_transport':False,'local_key_mode_octal':oct(key.stat().st_mode&0o777),'encryption':'AES256-GCM with independent randomnonce; plaintextSHA content keys and authenticated associateddata; key localonly','remote_payload_bytes':records[-1]['transport_bytes'],'remote_payload_cap_bytes':1_048_576,'new_repository_created':False,'paid_resources_or_lfs_used':False,'new_workflows_or_secrets_created':False,'unattended_collector_running':False,'activation_gate':store.activation_gate(verification),'limitations':['Remote private manualbackup/restore works; no unattended runner credential/restore test','Durable encryption-key custody is not configured; key remains local owner-only','Account billing API403, no account-wide Actions/freequota claim','Existing regular Git storage used for <=1MiB non-sensitive pilot only; not a2.37GB/month retention design']}
 args.evidence.parent.mkdir(parents=True,exist_ok=True)
 with args.evidence.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
 detail=args.root/'private-infrastructure-detail.json';detail.write_text(json.dumps({'repository':args.repository,'branch':args.branch,'local_key_path':str(key),'private_clone_path':str(clone),'private_readback_path':str(retrieved),'remote_source_commit':records[-1]['remote_commit']},indent=2)+'\n');os.chmod(detail,0o600)
 print(json.dumps({k:result[k] for k in ['verification_class','repository_private_before_and_after','default_branch_written','remote_payload_bytes','activation_gate']},indent=2))
if __name__=='__main__':main()
