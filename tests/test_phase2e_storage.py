from pathlib import Path
import json,os,sqlite3,hashlib
import pytest
from research.phase2e_20261217.storage import EncryptedSnapshotStore,StorageError,create_key

def setup(tmp_path,**kwargs):
 approved=tmp_path/'approved';approved.mkdir();key=create_key(approved/'key-custody'/'archive.key');source=approved/'live-archive';source.mkdir(mode=0o700)
 (source/'raw.json').write_text('{"synthetic":true}')
 with sqlite3.connect(source/'observations.sqlite') as db:db.execute('CREATE TABLE observations(id INTEGER PRIMARY KEY,value TEXT)');db.execute('INSERT INTO observations(value) VALUES(?)',('fixture',))
 store=EncryptedSnapshotStore(approved/'backup',key,approved_root=approved,**kwargs)
 return store,source,approved,key

def test_real_encrypted_backup_new_restore_sqlite_and_access_permissions(tmp_path):
 store,source,approved,key=setup(tmp_path);snap=store.snapshot(source);restored=store.restore(snap['snapshot_id'],approved/'restored-v1')
 assert restored['verified'] and not restored['overwrote_existing_history']
 assert (approved/'restored-v1/raw.json').read_bytes()==(source/'raw.json').read_bytes()
 with sqlite3.connect(approved/'restored-v1/observations.sqlite') as db:assert db.execute('SELECT value FROM observations').fetchone()[0]=='fixture'
 assert not any(key.name==Path(r['path']).name for r in restored['files'])
 assert all(p.stat().st_mode&0o077==0 for p in store.root.rglob('*') if p.is_file())
 assert all(b'"synthetic":true' not in p.read_bytes() for p in (store.root/'objects').rglob('*.bin'))

def test_unchanged_snapshot_deduplicates_cipher_objects_and_checkpoint(tmp_path):
 store,source,approved,key=setup(tmp_path);first=store.snapshot(source);before={str(p):p.read_bytes() for p in store.root.rglob('*.bin')};second=store.snapshot(source)
 assert second['snapshot_id']==first['snapshot_id'] and second['new_objects']==0 and second['unchanged_checkpoint']
 assert before=={str(p):p.read_bytes() for p in store.root.rglob('*.bin')}
 (source/'new.txt').write_text('additional-fixture')
 third=store.snapshot(source,expected_previous=first['snapshot_id']);assert third['snapshot_id']!=first['snapshot_id'] and third['new_objects']==2
 assert (store.root/'checkpoints'/(first['snapshot_id']+'.json')).is_file()


def test_restore_refuses_existing_live_history_or_tampered_ciphertext(tmp_path):
 store,source,approved,key=setup(tmp_path);snap=store.snapshot(source)
 with pytest.raises(StorageError,match='never overwrites'):store.restore(snap['snapshot_id'],source)
 manifest=store.manifest(snap['snapshot_id']);target=store._object(manifest['files'][0]['sha256']);raw=target.read_bytes();target.write_bytes(raw[:-1]+bytes([raw[-1]^1]))
 with pytest.raises(StorageError,match='authentication'):store.restore(snap['snapshot_id'],approved/'bad-restore')
 assert not (approved/'bad-restore').exists()

def test_wrong_key_and_public_key_permissions_reject(tmp_path):
 store,source,approved,key=setup(tmp_path);snap=store.snapshot(source);other=create_key(approved/'other.key');wrong=EncryptedSnapshotStore(store.root,other,approved_root=approved)
 with pytest.raises(StorageError,match='key mismatch'):wrong.restore(snap['snapshot_id'],approved/'wrong-key')
 os.chmod(key,0o644)
 with pytest.raises(StorageError,match='owner-only'):EncryptedSnapshotStore(store.root,key,approved_root=approved)

def test_path_symlink_credentials_and_lost_state_block(tmp_path):
 store,source,approved,key=setup(tmp_path)
 (source/'leak').symlink_to(key)
 with pytest.raises(StorageError,match='symlink'):store.snapshot(source)
 (source/'leak').unlink();(source/'credentials').write_text('synthetic-key')
 with pytest.raises(StorageError,match='credential'):store.snapshot(source)
 with pytest.raises(StorageError,match='source missing'):store.snapshot(approved/'missing')
 with pytest.raises(StorageError,match='isolated restore'):store.restore('a'*64,tmp_path/'outside')

def test_caps_and_compare_swap_prevent_unbounded_or_stale_checkpoint(tmp_path):
 store,source,approved,key=setup(tmp_path,max_bytes=50000,max_file_bytes=10000);first=store.snapshot(source)
 with pytest.raises(StorageError,match='changed concurrently'):store.snapshot(source,expected_previous='a'*64)
 (source/'large').write_bytes(b'X'*10001)
 with pytest.raises(StorageError,match='exceeds cap'):store.snapshot(source)
 assert store.latest()==first['snapshot_id']

def test_local_restore_does_not_claim_unattended_private_durability(tmp_path):
 store,source,approved,key=setup(tmp_path);gate=store.activation_gate({'remote_private_verified':True,'remote_restore_verified':True,'restore_verified':True,'free_or_cost_capped':True})
 assert gate['private'] and gate['durable'] and gate['restore_verified'] and not gate['ready']
 assert not gate['unattended_access_verified'] and not gate['durable_key_custody_verified']

def test_wal_database_is_backed_up_consistently(tmp_path):
 store,source,approved,key=setup(tmp_path)
 with sqlite3.connect(source/'observations.sqlite') as db:
  db.execute('PRAGMA journal_mode=WAL');db.execute('INSERT INTO observations(value) VALUES(?)',('wal-fixture',));db.commit()
  snap=store.snapshot(source);store.restore(snap['snapshot_id'],approved/'wal-restored')
 with sqlite3.connect(approved/'wal-restored/observations.sqlite') as restored:assert restored.execute('SELECT count(*) FROM observations').fetchone()[0]==2

def test_metadata_limit_prevents_success_pointer_and_cipher_objects_stay_capped(tmp_path):
 store,source,approved,key=setup(tmp_path,max_bytes=8800,max_file_bytes=8400)
 with pytest.raises(StorageError,match='cap'):store.snapshot(source)
 assert store.latest() is None and store.used_bytes()<=8800

def test_private_transport_never_uses_network_or_git_commit_for_unchanged_poll(tmp_path):
 from research.phase2e_20261217.storage_git import publish_checkpoint,namespace_path
 result=publish_checkpoint(None,repository='not-accessed',branch='not-accessed',worktree=tmp_path,namespace='research-storage/fixture',classification='approved_non_sensitive_metadata',semantic_change=False)
 assert result['status']=='unchanged_no_commit' and result['remote_receipts_deferred']
 with pytest.raises(StorageError,match='classification'):publish_checkpoint(None,repository='unused',branch='unused',worktree=tmp_path,namespace='research-storage/fixture',classification='restricted_provider_raw')
 with pytest.raises(StorageError,match='namespace'):namespace_path(tmp_path,'../../bad')
 (tmp_path/'research-storage').symlink_to(tmp_path/'other')
 with pytest.raises(StorageError,match='symlink'):namespace_path(tmp_path,'research-storage/fixture')

def test_private_transport_commands_have_bounded_timeout(tmp_path,monkeypatch):
 from research.phase2e_20261217 import storage_git
 recorded={}
 def fake(args,**kwargs):recorded.update(kwargs);return 'ok\n'
 monkeypatch.setattr(storage_git.subprocess,'check_output',fake)
 assert storage_git.command(['git','status'],timeout=7)=='ok' and recorded['timeout']==7
 with pytest.raises(StorageError,match='bounded subprocess'):storage_git.command(['git','status'],timeout=31)

def test_prior_fixture_restore_is_not_current_automated_runtime_restore(tmp_path):
 store,source,approved,key=setup(tmp_path)
 proof={'remote_private_verified':True,'remote_restore_verified':True,'restore_verified':True,'free_or_cost_capped':True,'unattended_access_verified':True,'durable_key_custody_verified':True}
 assert not store.activation_gate(proof)['ready']
 assert store.activation_gate(proof)['runtime_state_restored'] is False
 proof['runtime_state_restored']=True
 assert store.activation_gate(proof)['ready']

def test_staged_private_checkpoint_does_not_follow_concurrent_local_advancement(tmp_path):
 from research.phase2e_20261217.storage_git import staged_checkpoint
 store,source,approved,key=setup(tmp_path);first=store.snapshot(source)
 with staged_checkpoint(store,1_048_576) as (identity,stage,total):
  assert identity==first['snapshot_id']
  pointer=(stage/'latest.json').read_bytes()
  (source/'new-state.txt').write_text('a later independently committed state')
  second=store.snapshot(source)
  assert second['snapshot_id']!=identity and (stage/'latest.json').read_bytes()==pointer
  copied=tmp_path/'staged-private-store';__import__('shutil').copytree(stage,copied);__import__('os').chmod(copied,0o700)
  # The staged tree references only the original checkpoint, even though local latest advanced.
  assert json.loads((copied/'latest.json').read_text())['snapshot_id']==identity

def test_uncommitted_plaintext_temp_file_cannot_enter_encrypted_transport(tmp_path):
 from research.phase2e_20261217.storage_git import staged_checkpoint
 store,source,approved,key=setup(tmp_path);store.snapshot(source)
 leaked=store.root/'crashed-temp';leaked.mkdir();(leaked/'backup.sqlite').write_bytes(b'non-sensitive simulated incomplete plaintext temp')
 with pytest.raises(StorageError,match='unexpected or uncommitted'):
  with staged_checkpoint(store,1_048_576):pass
