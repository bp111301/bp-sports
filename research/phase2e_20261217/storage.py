"""Bounded private encrypted snapshots; no network, credentials or activation.

A restore uses a new destination, never replaces a live research/production tree.
SQLite backup is consistent; immutable AES-GCM objects deduplicate by plaintext SHA.
"""
from __future__ import annotations
from contextlib import contextmanager
from pathlib import Path,PurePosixPath
from datetime import datetime,timezone
import fcntl,hashlib,json,os,shutil,sqlite3,stat,tempfile
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

SCHEMA='phase2e-private-snapshot-v1';MAGIC=b'BPS2E01\x00'
class StorageError(ValueError):pass

def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(raw):return hashlib.sha256(raw).hexdigest()
def check_digest(value):
 if not isinstance(value,str) or len(value)!=64 or any(c not in '0123456789abcdef' for c in value):raise StorageError('SHA256 required')
 return value

def create_key(path):
 """Owner-only local key; caller must separately establish durable key custody."""
 path=Path(path);path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,'wb') as f:f.write(os.urandom(32));f.flush();os.fsync(f.fileno())
 return path

def _atomic(path,raw,*,exclusive=False):
 path=Path(path);path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 with tempfile.NamedTemporaryFile(dir=path.parent,prefix='.incoming-',delete=False) as f:
  tmp=Path(f.name);os.chmod(tmp,0o600);f.write(raw);f.flush();os.fsync(f.fileno())
 try:
  if exclusive:
   try:os.link(tmp,path)
   except FileExistsError:
    if path.read_bytes()!=raw:raise StorageError('immutable object collision')
  else:os.replace(tmp,path)
 finally:tmp.unlink(missing_ok=True)

class EncryptedSnapshotStore:
 def __init__(self,root,key_file,*,approved_root=Path('/workspace/bp-phase2e-data'),max_bytes=50_000_000,max_file_bytes=8_000_000):
  self.root=Path(root).resolve();self.approved=Path(approved_root).resolve();self.key_file=Path(key_file)
  if self.approved not in self.root.parents or self.root==self.approved:raise StorageError('dedicated approved private child required')
  repo=Path(__file__).resolve().parents[2]
  if repo==self.root or repo in self.root.parents:raise StorageError('store cannot be inside public repository')
  if self.key_file.is_symlink() or not self.key_file.is_file() or self.root in self.key_file.resolve().parents:raise StorageError('separate non-symlink key required')
  if stat.S_IMODE(self.key_file.stat().st_mode)&0o077:raise StorageError('key must have owner-only permissions')
  key=self.key_file.read_bytes()
  if len(key)!=32:raise StorageError('32-byte AES256 key required')
  self.aes=AESGCM(key);self.key_fingerprint=digest(key);self.max_bytes=max_bytes;self.max_file_bytes=max_file_bytes
  if not 1<=max_file_bytes<=max_bytes<=500_000_000:raise StorageError('bounded capacity required')
  self.root.mkdir(mode=0o700,parents=True,exist_ok=True)
  if stat.S_IMODE(self.root.stat().st_mode)&0o077:raise StorageError('store must have owner-only permissions')
  for n in ['objects','checkpoints']:
   if (self.root/n).is_symlink():raise StorageError('store directory symlink rejected')
   (self.root/n).mkdir(mode=0o700,exist_ok=True)
 @contextmanager
 def locked(self):
  if (self.root/'.store.lock').is_symlink():raise StorageError('lock symlink rejected')
  with (self.root/'.store.lock').open('a+b') as f:
   os.chmod(f.name,0o600);fcntl.flock(f,fcntl.LOCK_EX)
   try:yield
   finally:fcntl.flock(f,fcntl.LOCK_UN)
 def used_bytes(self):return sum(p.stat().st_size for p in self.root.rglob('*') if p.is_file() and p.name!='.store.lock')
 def _object(self,h):
  p=self.root/'objects'/h[:2]/(h+'.bin')
  if p.parent.is_symlink():raise StorageError('object directory symlink rejected')
  return p
 def _get(self,h):
  check_digest(h);p=self._object(h)
  if p.is_symlink():raise StorageError('object symlink rejected')
  raw=p.read_bytes()
  if not raw.startswith(MAGIC) or len(raw)<len(MAGIC)+28:raise StorageError('invalid encrypted envelope')
  try:plain=self.aes.decrypt(raw[len(MAGIC):len(MAGIC)+12],raw[len(MAGIC)+12:],(SCHEMA+':'+h).encode())
  except Exception as exc:raise StorageError('encrypted object authentication failed') from exc
  if digest(plain)!=h:raise StorageError('plaintext content hash mismatch')
  return plain
 def _put(self,plain):
  if len(plain)>self.max_file_bytes:raise StorageError('file capacity exceeded')
  h=digest(plain);p=self._object(h)
  if p.exists():
   if self._get(h)!=plain:raise StorageError('immutable plaintext conflict')
   return h,False
  nonce=os.urandom(12);raw=MAGIC+nonce+self.aes.encrypt(nonce,plain,(SCHEMA+':'+h).encode())
  if self.used_bytes()+len(raw)>self.max_bytes:raise StorageError('storage growth cap exceeded')
  _atomic(p,raw,exclusive=True);return h,True
 def latest(self):
  p=self.root/'latest.json'
  if not p.exists():return None
  d=json.loads(p.read_text());check_digest(d['snapshot_id']);return d['snapshot_id']
 def manifest(self,snapshot_id):
  check_digest(snapshot_id);p=self.root/'checkpoints'/(snapshot_id+'.json');outer=json.loads(p.read_text())
  if outer.get('schema')!=SCHEMA or outer.get('snapshot_id')!=snapshot_id or outer.get('key_fingerprint')!=self.key_fingerprint:raise StorageError('snapshot identity/key mismatch')
  plain=self._get(snapshot_id);body=json.loads(plain)
  if body.get('schema')!=SCHEMA:raise StorageError('manifest schema mismatch')
  paths=set()
  for row in body['files']:
   rel=PurePosixPath(row['path'])
   if rel.is_absolute() or '..' in rel.parts or str(rel) in {'','.','..'} or str(rel) in paths:raise StorageError('unsafe/duplicate manifest path')
   paths.add(str(rel));check_digest(row['sha256'])
  return body
 def snapshot(self,source,*,expected_previous=None):
  source=Path(source).resolve()
  if self.approved not in source.parents or source==self.root or self.root in source.parents or source in self.root.parents:raise StorageError('dedicated isolated source outside store required')
  if not source.is_dir():raise StorageError('source missing; never initialize replacement history')
  if self.key_file.resolve()==source or source in self.key_file.resolve().parents:raise StorageError('snapshot cannot include encryption key')
  with self.locked():
   previous=self.latest()
   if expected_previous is not None and previous!=expected_previous:raise StorageError('checkpoint changed concurrently')
   # Existing ObservationArchive writers honor this same lock. Snapshot one archive,
   # not unrelated distributed stores, so its DB/raw/receipts form a consistent set.
   if (source/'.archive.lock').is_symlink():raise StorageError('source lock symlink rejected')
   with (source/'.archive.lock').open('a+b') as lock:
    os.chmod(lock.name,0o600);fcntl.flock(lock,fcntl.LOCK_EX);files=[];new_objects=0
    for p in sorted(source.rglob('*')):
     if p.is_symlink():raise StorageError('source symlink rejected')
     if p.is_dir():
      if p.name=='.git':raise StorageError('Git source directory rejected')
      continue
     if not p.is_file():raise StorageError('special source file rejected')
     if p.name.endswith(('.lock','-wal','-shm')) or p.name.startswith('.incoming-'):continue
     if p.name in {'.env','credentials','id_rsa'} or p.suffix in {'.key','.pem'}:raise StorageError('credential/key source file rejected')
     if p.stat().st_size>self.max_file_bytes:raise StorageError('source file exceeds cap')
     if p.suffix in {'.sqlite','.db'}:
      with tempfile.TemporaryDirectory(dir=self.root) as tmp:
       backup=Path(tmp)/'backup.sqlite'
       with sqlite3.connect(f'file:{p.as_posix()}?mode=ro',uri=True) as src,sqlite3.connect(backup) as dst:
        src.backup(dst)
        if dst.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise StorageError('source SQLite integrity failure')
       plain=backup.read_bytes()
     else:plain=p.read_bytes()
     h,added=self._put(plain);new_objects+=added;files.append({'path':p.relative_to(source).as_posix(),'sha256':h,'bytes':len(plain),'sqlite':p.suffix in {'.sqlite','.db'}})
    body={'schema':SCHEMA,'files':files};snapshot_id,added=self._put(canonical(body));new_objects+=added
    outer={'schema':SCHEMA,'snapshot_id':snapshot_id,'key_fingerprint':self.key_fingerprint,'manifest_encrypted':True}
    checkpoint=self.root/'checkpoints'/(snapshot_id+'.json');latest_raw=canonical({'snapshot_id':snapshot_id})+b'\n'
    additional=(0 if checkpoint.exists() else len(canonical(outer))+1)+max(0,len(latest_raw)-(self.root/'latest.json').stat().st_size if (self.root/'latest.json').exists() else len(latest_raw))
    if self.used_bytes()+additional>self.max_bytes:raise StorageError('checkpoint metadata exceeds storage cap')
    _atomic(checkpoint,canonical(outer)+b'\n',exclusive=True)
    _atomic(self.root/'latest.json',canonical({'snapshot_id':snapshot_id})+b'\n')
    return {'snapshot_id':snapshot_id,'files':len(files),'new_objects':new_objects,'plaintext_bytes':sum(f['bytes'] for f in files),'physical_store_bytes':self.used_bytes(),'unchanged_checkpoint':snapshot_id==previous,'key_included':False}
 def restore(self,snapshot_id,destination):
  destination=Path(destination).resolve()
  if self.approved not in destination.parents or destination==self.root or self.root in destination.parents or destination in self.root.parents:raise StorageError('new isolated restore destination required')
  destination.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
  lock_path=destination.parent/('.restore-'+destination.name+'.lock')
  if lock_path.is_symlink():raise StorageError('restore lock symlink rejected')
  with self.locked(),lock_path.open('a+b') as lock:
   os.chmod(lock.name,0o600);fcntl.flock(lock,fcntl.LOCK_EX)
   if destination.exists():raise StorageError('restore never overwrites existing history')
   manifest=self.manifest(snapshot_id)
   with tempfile.TemporaryDirectory(dir=destination.parent,prefix='.restore-') as tmp:
    stage=Path(tmp)/'content';stage.mkdir(mode=0o700);restored=[]
    for row in manifest['files']:
     raw=self._get(row['sha256'])
     if len(raw)!=row['bytes']:raise StorageError('restored byte count mismatch')
     p=stage/row['path'];_atomic(p,raw,exclusive=True)
     if row['sqlite']:
      with sqlite3.connect(f'file:{p.as_posix()}?mode=ro',uri=True) as db:
       if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise StorageError('restored SQLite integrity failure')
     restored.append({'path':row['path'],'sha256':digest(raw),'bytes':len(raw)})
    if destination.exists():raise StorageError('restore destination appeared concurrently')
    os.rename(stage,destination)
   return {'snapshot_id':snapshot_id,'destination':str(destination),'files':restored,'verified':True,'overwrote_existing_history':False}
 def activation_gate(self,verification=None):
  v=verification or {};private=bool(v.get('remote_private_verified'));durable=bool(v.get('remote_restore_verified'));restore=bool(v.get('restore_verified'));unattended=bool(v.get('unattended_access_verified'));custody=bool(v.get('durable_key_custody_verified'));free=bool(v.get('free_or_cost_capped'))
  runtime=bool(v.get('runtime_state_restored'));ready=all([private,durable,restore,unattended,custody,free,runtime])
  return {'ready':ready,'private':private,'durable':durable,'restore_verified':restore,'free_or_cost_capped':free,'unattended_access_verified':unattended,'durable_key_custody_verified':custody,'runtime_state_restored':runtime,'reason':'verified private durable checkpoint and unattended access' if ready else 'Activation blocked until remote private restore, CURRENT runtime-state restoration, unattended credential access, durable encryption-key custody and resource limits are independently verified; local restore alone is insufficient.'}
