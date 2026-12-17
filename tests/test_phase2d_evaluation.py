from copy import deepcopy
import pytest
from research.phase2d_20261217.evaluation import make_protocol,validate_protocol

def test_frozen_candidate_and_no_retroactive_evaluation_start():
 p=make_protocol();assert validate_protocol(p);assert p['independent_results'] is None
 p['evaluation_start_at']='2026-12-01T00:00Z'
 with pytest.raises(ValueError,match='remain inactive'):validate_protocol(p)

def test_failed_calibration_cannot_be_activated():
 p=make_protocol();p['calibration_policy']='phase2c_platt'
 with pytest.raises(ValueError,match='failed Phase2C'):validate_protocol(p)

def test_missing_control_cannot_be_substituted_and_power_not_arbitrary():
 p=make_protocol();assert p['sample_plan']['development_n']==174
 assert p['sample_plan']['minimum_matched_games']>=p['sample_plan']['proper_score_n_at_2x_design']
 assert p['sample_plan']['minimum_matched_games']>=p['sample_plan']['accuracy_2pp_n_at_2x_design']
 p['primary_control']['same_cutoff_required']=False
 with pytest.raises(ValueError,match='unmatched'):validate_protocol(p)

def test_artifact_tampering_and_weakened_sample_gate_reject():
 p=make_protocol();p['candidate']['sha256']='a'*64
 with pytest.raises(ValueError,match='mismatch'):validate_protocol(p)
 p=make_protocol();p['sample_plan']['minimum_matched_games']=1
 with pytest.raises(ValueError,match='sample floor'):validate_protocol(p)

def test_compatibility_version_keeps_weights_but_requires_exact_adapter_manifest():
 from research.phase2d_20261217.evaluation import make_compat_protocol
 p=make_compat_protocol();assert p['candidate']['sha256']==make_protocol()['candidate']['sha256']
 assert p['candidate']['id']!=make_protocol()['candidate']['id']
 assert p['evaluation_start_at'] is None and p['enabled'] is False
 p['compatibility_manifest']['sha256']='b'*64
 with pytest.raises(ValueError,match='envelope changed'):validate_protocol(p)
