"""Leakage/serialization guards for the isolated football research output."""
from pathlib import Path
import importlib.util,json,hashlib
import numpy as np,pandas as pd,joblib
ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'research/phase2_20261216/football'
OUT=HERE/'runs/football-v3-20261216'
s=importlib.util.spec_from_file_location('football_phase2',HERE/'run.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def test_fit_preprocessing_uses_training_only():
 x=pd.DataFrame({'a':[1.,2.,np.nan,4.],'b':[np.nan]*4});model=m.fit(x,np.array([0,0,1,1]));before=model[0].statistics_.copy();p=model.predict_proba(pd.DataFrame({'a':[1e8,np.nan],'b':[np.nan,100.]}));np.testing.assert_array_equal(before,model[0].statistics_);assert np.isfinite(p).all()
def test_published_football_hashes_and_quarantine():
 for entry in json.loads((OUT/'artifacts.json').read_text()):assert hashlib.sha256((OUT/entry['file']).read_bytes()).hexdigest()==entry['sha256']
 p=pd.read_csv(OUT/'predictions.csv');assert not p.game_id.astype(str).eq('401869534').any();assert not p.duplicated(['sport','candidate','game_id']).any()
def test_reused_labels_never_claimed_prospective():
 p=pd.read_csv(OUT/'predictions.csv');assert p.evaluation.str.contains('reused').all();r=json.loads((OUT/'results.json').read_text());assert r['qualification']['NFL'].startswith('not qualified');assert r['qualification']['CFB'].startswith('not qualified')
 assert (OUT/'cfb_platt.joblib').exists() and (OUT/'cfb_isotonic.joblib').exists()

import pytest,copy

def nfl_fixture():
 r=json.loads((ROOT/'data/nfl/audit/forecast_receipts.jsonl').read_text().splitlines()[0]);away,home=r['game_id'].split('_')[2:];z=pd.Series(dict(away_team=away,home_team=home,qb_input_review_required=False));return r,z
@pytest.mark.parametrize('damage',['swapped_ledger','swapped_qb','naive','feature_future','actual_early','saved_early','missing_feature','nonfinite','review'])
def test_nfl_invalid_receipts_fail_closed(damage):
 r,z=nfl_fixture();required=list(r['features']);actual=None;saved=[]
 if damage=='swapped_ledger':z['home_team'],z['away_team']=z['away_team'],z['home_team']
 if damage=='swapped_qb':r['qb_evidence']['home']['team']='WRONG'
 if damage=='naive':r['captured_at_utc']='2026-11-25T02:11:24'
 if damage=='feature_future':r['feature_cutoff_utc']='2027-01-01T00:00Z'
 if damage=='actual_early':actual={'home_team':z.home_team,'away_team':z.away_team,'start_time_utc':'2026-11-24T00:00Z'}
 if damage=='saved_early':saved=['2026-11-24T00:00Z']
 if damage=='missing_feature':r['features'].pop(required[0])
 if damage=='nonfinite':r['features'][required[0]]=float('nan')
 if damage=='review':r['qb_evidence']['home']['qb_review_required']=True
 with pytest.raises(ValueError):m.validate_nfl_receipt(r,z,actual,required,saved)
def test_nfl_observed_assumptions_accepted_without_claiming_confirmed():
 r,z=nfl_fixture();assert m.validate_nfl_receipt(r,z,None,list(r['features']))
 assert r['qb_evidence']['home']['qb_evidence_state']=='unconfirmed'
