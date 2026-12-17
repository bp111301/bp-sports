"""Deterministic registry-to-report FIXTURE smoke; no real predictions/outcomes."""
from datetime import datetime,timezone
from pathlib import Path
import argparse,hashlib,json
from research.phase2d_20261217.registry import Registry
from research.phase2d_20261217.monitoring import build_report,write_report
ROOT=Path(__file__).resolve().parents[2]
def run(local,evidence):
 local=Path(local);evidence=Path(evidence);local.mkdir(parents=True,exist_ok=False);evidence.mkdir(parents=True,exist_ok=False)
 clock=[datetime.fromisoformat('2027-01-01T12:00:00+00:00')];db=local/'fixture.sqlite';reg=Registry(db,mode='fixture',clock=lambda:clock[0]);source={'url':'https://example.com/synthetic-fixture-only','sha256':'c'*64}
 for c in ['candidate','control']:
  reg.create_cohort({'cohort_id':c,'sport':'NHL','model_id':c,'model_version':'fixture-v1','model_artifact_sha256':('a' if c=='candidate' else 'b')*64,'activation_approved':False})
 dates=['2027-01-05','2027-01-10','2027-01-15','2027-01-20','2027-01-25','2027-01-28','2027-01-30','2027-02-02'];preds={}
 for i,day in enumerate(dates,1):
  gid=f'fixture:{i}';reg.observe_game({'game_id':gid,'sport':'NHL','home_id':f'home:{i}','away_id':f'away:{i}','scheduled_start':day+'T18:00:00Z','status':'pre','identity_status':'verified','source':source})
  for c in ['candidate','control']:reg.register_eligible(c,gid)
  if i<=5:
   for c,p in [('candidate',.6),('control',.4)]:
    d={'cohort_id':c,'game_id':gid,'model_id':c,'model_version':'fixture-v1','model_artifact_sha256':('a' if c=='candidate' else 'b')*64,'feature_manifest_sha256':'e'*64,'home_id':f'home:{i}','away_id':f'away:{i}','p_home':p,'p_away':1-p,'cutoff_at':day+'T17:00:00Z','input_validation_status':'verified','missingness_status':'complete','source_observations':[{'observation_id':'fixture-observation','first_observed_at':'2027-01-01T11:00:00Z','sha256':'d'*64}]}
    preds[(i,c)]=(reg.record_prediction(d),d)
 reg.record_block({'cohort_id':'candidate','game_id':'fixture:6','reason':'fixture_source_unavailable','details':{'failure_class':'source'}})
 clock[0]=datetime.fromisoformat('2027-01-25T17:00:00+00:00')
 for c,p in [('candidate',.3),('control',.4)]:
  old,d=preds[(5,c)];d=dict(d,p_home=p,p_away=1-p,cutoff_at='2027-01-25T17:30:00Z',previous_prediction_id=old['prediction_id']);reg.record_prediction(d)
 clock[0]=datetime.fromisoformat('2027-01-31T12:00:00+00:00')
 for i in range(1,6):reg.grade(f'fixture:{i}',{'home_id':f'home:{i}','away_id':f'away:{i}','home_score':3,'away_score':1,'status':'final','identity_status':'verified','source':source})
 clock[0]=datetime.fromisoformat('2027-01-31T13:00:00+00:00');reg.grade('fixture:1',{'home_id':'home:1','away_id':'away:1','home_score':1,'away_score':3,'status':'final','identity_status':'verified','source':{'url':'https://example.com/synthetic-correction-only','sha256':'f'*64},'correction_reason':'fixture official correction','correction_evidence':'synthetic receipt'})
 before=hashlib.sha256(db.read_bytes()).hexdigest();snapshot=reg.export_snapshot();report=build_report(snapshot,'candidate','2027-01-31T23:00:00Z','control');result=write_report(report,evidence/'reports_v1');after=hashlib.sha256(db.read_bytes()).hexdigest();assert before==after
 x=report['cumulative'];assert x['eligible_games']==7 and x['predicted_games']==5 and x['blocked_games']==1 and x['missing_games']==1 and x['graded_games']==5 and x['paired_initial']['n']==5 and x['paired_closing']['n']==5
 with (evidence/'fixture_snapshot.json').open('x') as f:json.dump(snapshot,f,indent=2);f.write('\n')
 manifest={'verification_class':'synthetic fixture registry-to-report integration; NO prospective model evidence','executed_at':datetime.now(timezone.utc).isoformat(),'registry_database_path':str(db),'registry_database_sha256':before,'registry_bytes_unchanged_after_reporting':True,'generated_report_hashes':result,'registered_eligible_games':8,'due_eligible_games':7,'not_yet_due_games':1,'predicted_games':5,'blocked_games':1,'missing_games':1,'graded_games':5,'paired_initial_games':5,'paired_closing_games':5,'official_correction_games':x['official_correction_games'],'active_candidates':0,'actual_prospective_predictions':0,'public_records_written':False,'source_code_sha256':hashlib.sha256((ROOT/'research/phase2d_20261217/monitoring.py').read_bytes()).hexdigest()}
 with (evidence/'smoke_validation_v1.json').open('x') as f:json.dump(manifest,f,indent=2);f.write('\n')
 print(json.dumps(manifest,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--local',type=Path,default=Path('/workspace/bp-phase2d-data/monitoring_fixture_v1'));p.add_argument('--evidence',type=Path,default=ROOT/'reports/bp_sports_2_0_phase2d/evidence/monitoring');a=p.parse_args();run(a.local,a.evidence)
