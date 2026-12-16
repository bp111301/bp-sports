import importlib.util
from pathlib import Path
import numpy as np
import pytest

MODULE=Path(__file__).resolve().parents[1]/'research/phase2_20261216/calibration/run.py'
spec=importlib.util.spec_from_file_location('phase2_calibration',MODULE)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def test_utc_date_partitions_do_not_overlap():
 import pandas as pd
 d=pd.DataFrame({'day':['2026-01-%02d'%i for i in range(1,21) for _ in range(2)]})
 p=m.partitions(d);sets=[set(v.day) for v in p.values()]
 assert all(not sets[i]&sets[j] for i in range(3) for j in range(i))
 assert sum(len(v) for v in p.values())==len(d)

@pytest.mark.parametrize('kind',['raw','platt','beta','isotonic','temperature'])
def test_finite_calibration_on_extreme_probabilities(kind):
 p=np.array([0,.1,.2,.4,.6,.8,.9,1.]);y=np.array([0,0,1,0,1,1,0,1])
 model=m.fit(p,y,kind);q=m.predict(model,p,kind)
 assert np.isfinite(q).all() and ((q>=0)&(q<=1)).all()
 assert np.isfinite(m.metrics(y,q)['log_loss'])

def test_refuse_output_overwrite(tmp_path):
 out=tmp_path/'run';out.mkdir()
 with pytest.raises(FileExistsError):m.main(tmp_path/'absent.csv',out)
