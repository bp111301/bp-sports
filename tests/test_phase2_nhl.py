import importlib.util
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
spec=importlib.util.spec_from_file_location('phase2_nhl',Path(__file__).parents[1]/'research/phase2_20261216/nhl/run.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def test_invalid_identity_blocks():
 assert not m.valid_identity(None,4)
 assert not m.valid_identity(4,4)
 assert not m.valid_identity('bogus',5)
 assert m.valid_identity(4,5)
def test_missing_family_uses_fallback_without_empty_full_inference():
 class Full:
  def predict_proba(self,x):raise AssertionError('No valid full rows: must not call')
 class Base:
  def predict_proba(self,x):return np.tile([.4,.6],(len(x),1))
 p,mask=m.predict_safe(Full(),Base(),pd.DataFrame({'base':[1,2],'pp':[np.nan,1e20]}),['base','pp'],['base'])
 assert mask.all() and np.allclose(p,.6)
def test_schema_absence_blocks():
 with pytest.raises(ValueError):m.predict_safe(None,None,pd.DataFrame({'base':[1]}),['base','pp'],['base'])
def test_current_outcome_does_not_change_current_features():
 d=pd.DataFrame([dict(season='20232024',game_date=pd.Timestamp('2023-10-01'),game_id=1,home_team='A',away_team='B',home_win=1,home_score=3,away_score=2),dict(season='20232024',game_date=pd.Timestamp('2023-10-03'),game_id=2,home_team='A',away_team='B',home_win=0,home_score=1,away_score=4)])
 a=m.old.base.build_features(d);d.loc[1,['home_win','home_score','away_score']]=[1,9,0];b=m.old.base.build_features(d);pd.testing.assert_frame_equal(a,b)
