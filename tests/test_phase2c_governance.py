from datetime import datetime,timezone
import json
import pytest
from research.phase2c_20261217.governance import (write_once,freeze_bundle,verify_bundle,assert_separate_windows,paired_accuracy_sample,validate_shadow_record,digest)

def test_published_experiment_cannot_be_replaced(tmp_path):
    p=tmp_path/'run.json';write_once(p,{'failed':True})
    with pytest.raises(FileExistsError):write_once(p,{'failed':False})
    assert json.loads(p.read_text())=={'failed':True}

def test_freeze_verifies_spec_and_weights(tmp_path):
    weights=tmp_path/'weights.json';weights.write_text('[1,2]')
    freeze_bundle(tmp_path/'bundle',{'id':'research-v1'},[weights]);verify_bundle(tmp_path/'bundle/freeze.json')
    weights.write_text('[1,3]')
    with pytest.raises(ValueError,match='artifact changed'):verify_bundle(tmp_path/'bundle/freeze.json')

def test_calibration_cannot_overlap_evaluation():
    assert assert_separate_windows(['2024-01-01T00:00Z'],['2024-02-01T00:00Z'],['2024-03-01T00:00Z'])
    with pytest.raises(ValueError):assert_separate_windows(['2024-01-01T00:00Z'],['2024-02-01T00:00Z'],['2024-02-01T00:00Z'])
    with pytest.raises(ValueError):assert_separate_windows(['2024-01-01'],['2024-02-01'],['2024-03-01'])

def test_small_effect_requires_thousands_and_impossible_discordance_blocked():
    assert paired_accuracy_sample(.02,.25)['n']>7000
    assert not paired_accuracy_sample(.03,.01)['feasible']

def record():
    d={'model_version':'research-only-v1','game_id':'provider:1','sport':'NHL','created_at':'2027-01-01T16:00Z','cutoff_at':'2027-01-01T17:00Z','kickoff_at':'2027-01-01T18:00Z','probability_home':.6,'input_manifest_sha256':'a'*64,'kind':'original'}
    d['record_sha256']=digest(d);return d

def test_shadow_contract_disallows_postkickoff_revision_and_tampering():
    r=record();assert validate_shadow_record(r)
    r['probability_home']=.9
    with pytest.raises(ValueError,match='hash mismatch'):validate_shadow_record(r)
    r=record();r['created_at']='2027-01-01T19:00Z'
    with pytest.raises(ValueError,match='before cutoff'):validate_shadow_record(r)
    r=record();r['kind']='pregame_revision';r['record_sha256']=digest({k:v for k,v in r.items() if k!='record_sha256'})
    with pytest.raises(ValueError,match='parent required'):validate_shadow_record(r)
