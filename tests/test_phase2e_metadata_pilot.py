import json,sqlite3
from pathlib import Path
import pytest
from research.phase2e_20261217.metadata_pilot import run as initial_run
from research.phase2e_20261217.metadata_recovery import run as recovery_run

def private_config(tmp_path):
 p=tmp_path/'private.json';p.write_text(json.dumps({'repository':'fixture/private','branch':'research/phase2e-fixture','local_key_path':str(tmp_path/'unused.key')}));return p

def test_initial_pilot_refuses_existing_root_before_any_external_operation(tmp_path):
 root=tmp_path/'existing';root.mkdir()
 with pytest.raises(ValueError,match='never rerun'):initial_run(private_config(tmp_path),root,run_id='fixture',namespace='research-storage/fixture')

def test_recovery_requires_actual_restored_control_database(tmp_path):
 with pytest.raises(ValueError,match='actual prior restored'):recovery_run(private_config(tmp_path),tmp_path/'missing','research-storage/fixture')

def test_recovery_never_refunds_or_reinitializes_missing_prior_quota(tmp_path,monkeypatch):
 import research.phase2e_20261217.metadata_recovery as module
 monkeypatch.setattr(module,"ROOT",tmp_path/"isolated-report-root")
 root=tmp_path/'pilot';control=root/'restored-collector';control.mkdir(parents=True)
 with sqlite3.connect(control/'control.sqlite') as c:c.execute('CREATE TABLE daily(day TEXT,bucket TEXT,requests INTEGER,charged_bytes INTEGER)')
 with pytest.raises(ValueError,match='refusing quota reset'):recovery_run(private_config(tmp_path),root,'research-storage/fixture')
 with sqlite3.connect(control/'control.sqlite') as c:assert c.execute('SELECT COUNT(*) FROM daily').fetchone()[0]==0
