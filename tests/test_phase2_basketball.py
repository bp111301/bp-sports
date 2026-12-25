import importlib.util,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'research/phase2_20261216/basketball'
spec=importlib.util.spec_from_file_location('phase2_basketball',P/'run.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
def test_chronological_partitions_and_game_disjointness():
 d=json.loads((P/'run_v1/protocol.json').read_text())
 for sport,s in d['splits'].items():
  assert s['cuts']==sorted(s['cuts']);parts=list(s['ids'].values());assert all(parts)
  assert sum(map(len,parts))==len(set(x for p in parts for x in p))
def test_output_hashes_and_no_promotion():
 import hashlib
 for row in json.loads((P/'run_v1/manifest.json').read_text()):
  if row['path'].startswith('research/phase2_20261216/'):
   assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
 assert json.loads((P/'run_v1/results.json').read_text())['selected_status']=='research_only_no_untouched_holdout'
def test_proper_scores_and_uncertainty_are_finite():
 r=module.metric(np.array([0,1]),np.array([0.,1.]))
 assert r['accuracy']==1 and np.isfinite(list(r.values())).all()

def paired_fixture():
 import copy
 r=dict(game_id='g1',home_team_id='1',away_team_id='2',start_time_utc='2026-11-01T20:00:00Z',created_at_utc='2026-11-01T18:00:00Z',home_win_prob=.6,actual_home_win=1)
 return dict(game_id='g1',control=copy.deepcopy(r),challenger=copy.deepcopy(r),feature_state_as_of_utc='2026-11-01T17:00:00Z')

def test_capture_boundary_and_timezone_fail_closed():
 import pytest
 r=paired_fixture()['control']
 with pytest.raises(ValueError,match='late_capture'):module.validate_capture(r,'2026-11-01T18:00:00Z')
 r['created_at_utc']='2026-11-01T17:59:59'
 with pytest.raises(ValueError,match='naive_timestamp'):module.validate_capture(r,'2026-11-01T20:00:00Z')

def test_paired_identity_capture_and_feature_state_mutations():
 import pytest
 assert module.validate_pair(paired_fixture())
 for field,value in [('game_id','different'),('home_team_id','2'),('away_team_id','1'),('created_at_utc','2026-11-01T19:00:00Z'),('start_time_utc','2026-11-01T21:00:00Z')]:
  p=paired_fixture();p['challenger'][field]=value
  with pytest.raises(ValueError,match='paired_'):module.validate_pair(p)
 p=paired_fixture();p['feature_state_as_of_utc']='2026-11-01T18:00:01Z'
 with pytest.raises(ValueError,match='future_feature_state'):module.validate_pair(p)

def test_v2_scoped_uncertainty_and_conservative_coverage_denominator():
 d=json.loads((P/'run_v2/results.json').read_text())
 assert len(d['uncertainty'])==2
 assert all('selected_accuracy_delta_ci95' not in x for x in d['comparisons'])
 for c in d['coverage'].values():
  assert c['accepted']+c['excluded']==c['source_denominator']
  assert c['declared_coverage_gate']==.95
