"""Manual bounded existing-private-Git checkpoint transport, no workflow/secret creation.

Only synthetic fixtures or explicitly approved non-sensitive metadata are accepted.
No default branch, force push, destructive reset or paid Git LFS operation exists.
"""
from pathlib import Path,PurePosixPath
from contextlib import contextmanager
import hashlib,json,os,re,shutil,subprocess,tempfile,fcntl,time
from .storage import EncryptedSnapshotStore,StorageError

ALLOWED_CLASSES={'synthetic_fixture','approved_non_sensitive_metadata'}
def command(args,cwd=None,*,timeout=30):
 if not 1<=timeout<=30:raise StorageError('bounded subprocess timeout required')
 return subprocess.check_output(args,cwd=cwd,text=True,stderr=subprocess.PIPE,timeout=timeout).strip()
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def private_info(repository):
 if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repository):raise StorageError('exact repository identifier required')
 d=json.loads(command(['gh','api','repos/'+repository]))
 if not d.get('private') or d.get('archived') or not d.get('permissions',{}).get('push'):raise StorageError('existing private writable repository required')
 if d.get('size',0)>100000:raise StorageError('repository exceeds conservative pilot size bound')
 return d

def prepare(repository,branch,worktree,*,approved_root=Path('/workspace/bp-phase2e-data')):
 info=private_info(repository)
 if not re.fullmatch(r'research/phase2e-[A-Za-z0-9_./-]+',branch) or branch==info['default_branch']:raise StorageError('dedicated research branch required')
 command(['git','check-ref-format','--branch',branch])
 worktree=Path(worktree).resolve();approved_root=Path(approved_root).resolve()
 if approved_root not in worktree.parents:raise StorageError('isolated private transport worktree required')
 url='https://github.com/'+repository+'.git'
 if worktree.exists():
  if not (worktree/'.git').is_dir() or command(['git','remote','get-url','origin'],worktree)!=url:raise StorageError('foreign transport worktree')
  if command(['git','status','--porcelain'],worktree):raise StorageError('transport worktree has uncommitted changes')
  if command(['git','branch','--show-current'],worktree)!=branch:raise StorageError('transport branch mismatch')
  command(['git','fetch','origin',branch],worktree);command(['git','merge','--ff-only','origin/'+branch],worktree)
  if command(['git','rev-parse','HEAD'],worktree)!=command(['git','rev-parse','origin/'+branch],worktree):raise StorageError('unpublished local history requires a new verified readback worktree')
 else:
  worktree.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
  command(['git','clone','--quiet','--no-hardlinks',url,str(worktree)])
  exists=command(['git','ls-remote','--heads','origin','refs/heads/'+branch],worktree)
  command(['git','switch','--track','-c',branch,'origin/'+branch] if exists else ['git','switch','-c',branch],worktree)
 return worktree,info

def namespace_path(worktree,namespace):
 p=PurePosixPath(namespace)
 if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0]!='research-storage':raise StorageError('dedicated safe research-storage namespace required')
 target=Path(worktree)/str(p)
 for ancestor in [target,*target.parents]:
  if ancestor==Path(worktree):break
  if ancestor.is_symlink():raise StorageError('namespace symlink rejected')
 return target

@contextmanager
def staged_checkpoint(store,max_transport_bytes):
 """Freeze exact encrypted tree under the same lock as local snapshot writers."""
 if not 1<=max_transport_bytes<=50_000_000:raise StorageError('bounded transport capacity required')
 with tempfile.TemporaryDirectory(dir=store.root.parent,prefix='.private-publish-') as tmp:
  stage=Path(tmp)/'encrypted-tree';stage.mkdir(mode=0o700)
  with store.locked():
   snapshot_id=store.latest()
   if not snapshot_id:raise StorageError('local verified checkpoint required')
   store.manifest(snapshot_id);total=0
   for p in sorted(store.root.rglob('*')):
    if p.is_symlink():raise StorageError('store transport symlink rejected')
    if not p.is_file() or p.name=='.store.lock':continue
    rel=p.relative_to(store.root);name=rel.as_posix()
    allowed=name=='latest.json' or re.fullmatch(r'checkpoints/[0-9a-f]{64}\.json',name) or re.fullmatch(r'objects/[0-9a-f]{2}/[0-9a-f]{64}\.bin',name)
    if not allowed:raise StorageError('unexpected or uncommitted store file blocks publication')
    if rel.parts[0]=='objects' and rel.parts[1]!=p.stem[:2]:raise StorageError('object content path mismatch')
    total+=p.stat().st_size
    if total>max_transport_bytes:raise StorageError('private transport payload cap exceeded')
    target=stage/rel;target.parent.mkdir(mode=0o700,parents=True,exist_ok=True);shutil.copyfile(p,target);os.chmod(target,0o600)
   if json.loads((stage/'latest.json').read_text())['snapshot_id']!=snapshot_id:raise StorageError('staged checkpoint pointer mismatch')
  # Git/network calls happen only after the archive/store lock is released.
  yield snapshot_id,stage,total

@contextmanager
def transport_lock(worktree,*,approved_root,timeout=30):
 worktree=Path(worktree).resolve();approved_root=Path(approved_root).resolve()
 if approved_root not in worktree.parents:raise StorageError('isolated private transport worktree required')
 worktree.parent.mkdir(mode=0o700,parents=True,exist_ok=True);path=worktree.parent/(worktree.name+'.transport.lock')
 if path.is_symlink():raise StorageError('transport lock symlink rejected')
 with path.open('a+b') as f:
  os.chmod(path,0o600);start=time.monotonic()
  while True:
   try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);break
   except BlockingIOError:
    if time.monotonic()-start>=timeout:raise TimeoutError('private transport busy; retry safely later')
    time.sleep(.02)
  try:yield
  finally:fcntl.flock(f,fcntl.LOCK_UN)

def publish_checkpoint(store,*,repository,branch,worktree,namespace,classification,expected_remote_snapshot=None,semantic_change=True,max_transport_bytes=1_048_576,approved_root=Path('/workspace/bp-phase2e-data')):
 if classification not in ALLOWED_CLASSES:raise StorageError('source rights/classification not approved for this transport')
 if not semantic_change:return {'status':'unchanged_no_commit','git_commit_created':False,'remote_receipts_deferred':True,'note':'No semantic change: local polling receipts are not a new durable checkpoint. No unattended durability claim.'}
 with staged_checkpoint(store,max_transport_bytes) as (snapshot_id,stage,total),transport_lock(worktree,approved_root=approved_root):
  tree,info=prepare(repository,branch,worktree,approved_root=approved_root);dest=namespace_path(tree,namespace)
  remote_latest=json.loads((dest/'latest.json').read_text())['snapshot_id'] if (dest/'latest.json').exists() else None
  if remote_latest!=expected_remote_snapshot:raise StorageError('remote checkpoint changed or required restore was not supplied')
  if remote_latest:
   for p in dest.rglob('*'):
    if p.is_symlink():raise StorageError('remote namespace symlink rejected')
    if p.is_file() and p.name!='latest.json':
     local=stage/p.relative_to(dest)
     if not local.is_file() or sha(local)!=sha(p):raise StorageError('local checkpoint omits/changes prior remote history')
  dest.mkdir(mode=0o700,parents=True,exist_ok=True)
  for p in sorted(stage.rglob('*')):
   if not p.is_file():continue
   target=dest/p.relative_to(stage);target.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
   if target.exists() and target.name!='latest.json' and sha(target)!=sha(p):raise StorageError('immutable remote artifact conflict')
   shutil.copyfile(p,target)
  if json.loads((dest/'latest.json').read_text())['snapshot_id']!=snapshot_id:raise StorageError('transport checkpoint identity mismatch')
  command(['git','add','--',namespace],tree);changed=bool(command(['git','diff','--cached','--name-only'],tree))
  if changed:
   command(['git','commit','-m','Persist approved isolated research checkpoint '+snapshot_id[:12]],tree)
   command(['git','push','origin','HEAD:refs/heads/'+branch],tree)
  commit=command(['git','rev-parse','HEAD'],tree)
  return {'status':'published' if changed else 'unchanged_no_commit','git_commit_created':changed,'remote_private_verified':True,'snapshot_id':snapshot_id,'remote_branch':branch,'remote_commit':commit,'namespace':namespace,'transport_bytes':total,'classification':classification,'default_branch_written':False,'paid_resources_or_lfs_used':False,'unattended_access_verified':False,'stable_encrypted_tree_staged_under_store_lock':True}

def retrieve_checkpoint(*,repository,branch,worktree,namespace,local_store,key_file,restore_destination,max_transport_bytes=1_048_576,approved_root=Path('/workspace/bp-phase2e-data')):
 local_store=Path(local_store).resolve();approved_root=Path(approved_root).resolve()
 if local_store.exists() or approved_root not in local_store.parents:raise StorageError('new isolated readback store required')
 with transport_lock(worktree,approved_root=approved_root):
  tree,info=prepare(repository,branch,worktree,approved_root=approved_root);src=namespace_path(tree,namespace)
  if not (src/'latest.json').is_file():raise StorageError('remote checkpoint missing; never create replacement state')
  if any(p.is_symlink() for p in src.rglob('*')):raise StorageError('remote transport symlink rejected')
  total=sum(p.stat().st_size for p in src.rglob('*') if p.is_file())
  if total>max_transport_bytes:raise StorageError('readback cap exceeded')
  shutil.copytree(src,local_store,symlinks=True)
  for p in [local_store,*local_store.rglob('*')]:
   if p.is_symlink():raise StorageError('remote symlink rejected')
   os.chmod(p,0o700 if p.is_dir() else 0o600)
  commit=command(['git','rev-parse','HEAD'],tree)
 store=EncryptedSnapshotStore(local_store,key_file,approved_root=approved_root,max_bytes=max_transport_bytes,max_file_bytes=min(8_000_000,max_transport_bytes))
 snapshot_id=store.latest();result=store.restore(snapshot_id,restore_destination)
 result.update(remote_private_verified=True,remote_restore_verified=True,transport_bytes=total,remote_commit=commit,unattended_access_verified=False)
 return result
