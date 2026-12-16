import importlib.util
from pathlib import Path
import pandas as pd
import pytest
spec=importlib.util.spec_from_file_location('cfb_settlement_guard',Path('research/cfb/settlement_guard.py'));g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
NOW=pd.Timestamp('2026-10-07T09:00Z')
def prediction():return dict(prediction_id='test',game_id=1,home_team='Troy',away_team='Southern Mississippi',predicted_winner='Troy',home_win_prob=.7,snapshot_created_utc='2026-10-06T18:00Z',kickoff_utc='2026-10-07T00:00Z')
def final():return dict(game_id=1,home_team='Troy',away_team='Southern Miss',start_date='2026-10-07T00:00Z',start_time_tbd=False,completed=True,home_points=30,away_points=20)
def test_numeric_in_progress_scores_and_placeholders_do_not_settle():
 assert g.result_for(prediction(),{**final(),'completed':False},NOW) is None
 for update in [dict(home_points=20),dict(home_points=20.5),dict(home_points=-1),dict(home_points=float('nan')),dict(start_time_tbd=True)]:assert g.result_for(prediction(),{**final(),**update},NOW) is None

def test_final_correctly_settles_aliases_without_altering_snapshot():
 p=prediction();before=p.copy();result=g.result_for(p,final(),NOW)
 assert result['actual_winner']=='Troy' and result['correct']==1 and result['brier']==pytest.approx(.09)
 assert p==before

def test_actual_rescheduled_kickoff_controls_pregame_validity():
 assert g.result_for(prediction(),{**final(),'start_date':'2026-10-06T17:00Z'},NOW) is None
 assert g.result_for(prediction(),{**final(),'start_date':'2026-10-07T23:00Z'},NOW) is None
 assert g.result_for(prediction(),final(),NOW) is not None

def test_wrong_home_away_and_pre_freeze_shadow_snapshots_rejected():
 assert g.result_for(prediction(),{**final(),'away_team':'Alabama'},NOW) is None
 assert g.result_for(prediction(),final(),NOW,'2026-10-06T19:00Z') is None
 assert g.result_for(prediction(),final(),NOW,'2026-10-06T17:00Z') is not None

def test_duplicate_schedule_or_prediction_ids_rejected():
 with pytest.raises(ValueError):g.schedule_index(pd.DataFrame([final(),final()]))
 with pytest.raises(ValueError):g.checked_schedule_fields(pd.DataFrame([prediction(),prediction()]),g.schedule_index(pd.DataFrame([final()])))

def test_current_kickoff_metadata_preserves_original_snapshot_time():
 p=prediction();d=g.checked_schedule_fields(pd.DataFrame([p]),g.schedule_index(pd.DataFrame([{**final(),'start_date':'2026-10-07T23:00Z'}])))
 assert d.iloc[0].kickoff_utc==p['kickoff_utc'] and d.iloc[0].schedule_kickoff_utc=='2026-10-07T23:00Z'

def test_candidate_b_bundle_integrity():
 m=g.verify_bundle('model/cfb/v2/candidate_b_bundle.joblib','model/cfb/v2/candidate_b_manifest.json');assert m['version']=='CFB_V2_CANDIDATE_B'



def test_ul_monroe_final_settles_both_saved_team_name_variants():
 now=pd.Timestamp('2026-10-20T14:00Z')
 p=dict(prediction_id='CFBV1_2026_401871091',game_id=401871091,
        home_team='Louisiana Monroe',away_team='Louisiana Tech',
        predicted_winner='Louisiana Tech',home_win_prob=.2,
        snapshot_created_utc='2026-10-10T09:07:42Z')
 actual=dict(game_id=401871091,home_team='UL Monroe',away_team='Louisiana Tech',
             start_date='2026-10-18T00:00Z',start_time_tbd=False,
             completed=True,home_points=0,away_points=24)
 before=p.copy()
 for freeze in (None,'2026-10-06T14:09:17Z'):
  result=g.result_for(p,actual,now,freeze)
  assert result['correct']==1 and result['actual_winner']=='Louisiana Tech'
  assert result['home_points_final']==0 and result['away_points_final']==24
 assert p==before
 assert g.result_for(p,{**actual,'home_team':'Louisiana'},now) is None
 assert g.result_for(p,{**actual,'completed':False},now) is None


def test_cfb_rechecks_kickoff_after_inference_and_requires_confirmed_time():
    module=g
    start=pd.Timestamp('2026-11-14T17:00Z')
    rows=pd.DataFrame([dict(kickoff_utc=start.isoformat(),snapshot_created_utc=(start-pd.Timedelta(seconds=2)).isoformat(),kickoff_time_tbd=v) for v in [False,True,None]])
    assert len(module.eligible_snapshots(rows,start-pd.Timedelta(seconds=1)))==1
    assert module.eligible_snapshots(rows,start).empty
    assert module.eligible_snapshots(rows,start+pd.Timedelta(seconds=1)).empty


def test_cfb_result_writer_preserves_original_forecast_precision(tmp_path):
    module=g
    path=tmp_path/'ledger.csv'
    path.write_text('prediction_id,home_win_prob,status,correct\np1,0.7000000000000000123,PREGAME_SNAPSHOT,\n')
    before=pd.read_csv(path,float_precision='round_trip');after=before.copy()
    after.loc[0,['correct','status']]=[1,'SETTLED']
    after['schedule_kickoff_utc']='2026-11-14T17:00Z'
    module.write_results(path,before,after)
    assert '0.7000000000000000123' in path.read_text()
    assert pd.read_csv(path).iloc[0].correct==1


def test_neutral_reversal_maps_scores_to_saved_forecast_order():
 p=prediction();before=p.copy()
 actual={**final(),'home_team':'Southern Miss','away_team':'Troy',
         'home_points':20,'away_points':30,'neutral_site':True}
 result=g.result_for(p,actual,NOW)
 assert result['correct']==1 and result['actual_winner']=='Troy'
 assert result['home_points_final']==30 and result['away_points_final']==20
 assert result['brier']==pytest.approx(.09) and p==before
 for update in ({'neutral_site':False},{'game_id':2},{'away_team':'Alabama'}):
  assert g.result_for(p,{**actual,**update},NOW) is None


def test_100_cfb_settlement_runs_leave_git_clean(tmp_path,monkeypatch):
 import subprocess,sys
 root=Path(__file__).resolve().parents[1]
 monkeypatch.syspath_prepend(str(root/'research/cfb'))
 spec=importlib.util.spec_from_file_location('phase1_cfb_settler',root/'research/cfb/settle_predictions.py');settler=importlib.util.module_from_spec(spec);spec.loader.exec_module(settler)
 row=prediction();row.update(g.result_for(row,final(),NOW));row['status']='SETTLED'
 ledger=tmp_path/'ledger.csv';schedule=tmp_path/'schedule.csv';summary=tmp_path/'summary.json'
 pd.DataFrame([row]).to_csv(ledger,index=False);pd.DataFrame([final()]).to_csv(schedule,index=False)
 monkeypatch.setattr(sys,'argv',['settle','--ledger',str(ledger),'--schedule',str(schedule),'--summary',str(summary)])
 settler.main();monkeypatch.chdir(tmp_path)
 subprocess.run(['git','init','-q'],check=True);subprocess.run(['git','add','.'],check=True)
 subprocess.run(['git','-c','user.name=Test','-c','user.email=test@example.invalid','commit','-qm','fixture'],check=True)
 for _ in range(100):settler.main()
 assert subprocess.check_output(['git','status','--porcelain'])==b''
