"""Explicit synthetic registry integration. No real predictions/cohorts activated."""
from pathlib import Path
import hashlib,json
from research.phase2d_20261217.registry import Registry,sha
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'reports/bp_sports_2_0_phase2d/evidence/registry'
DATA=Path('/workspace/bp-phase2d-data/registry/fixture_v1')
class FixtureClock:
    def __init__(self):self.value='2027-01-01T10:00Z'
    def __call__(self):return self.value

def run():
    DATA.mkdir(parents=True,exist_ok=False);OUT.mkdir(parents=True,exist_ok=True)
    clock=FixtureClock();r=Registry(DATA/'shadow.sqlite',mode='fixture',clock=clock)
    source_payload={'fixture':True,'statement':'Synthetic deterministic data, not prospective observation or model qualification'}
    raw=json.dumps(source_payload,sort_keys=True).encode();(DATA/'synthetic_source.json').write_bytes(raw);rawhash=hashlib.sha256(raw).hexdigest();src={'url':'https://fixture.invalid/synthetic','sha256':rawhash}
    for cid,mid in [('candidate-fixture','candidate-fixture'),('control-fixture','control-fixture')]:
        r.create_cohort({'cohort_id':cid,'sport':'NHL','model_id':mid,'model_version':'synthetic-v1','model_artifact_sha256':sha({'fixture':True,'model':mid}),'activation_approved':False})
    for i in range(1,5):
        gid='fixture-game:'+str(i);r.observe_game({'game_id':gid,'sport':'NHL','home_id':'fixture-home:'+str(i),'away_id':'fixture-away:'+str(i),'scheduled_start':'2027-01-01T18:00Z','actual_start':None,'status':'pre','identity_status':'verified','source':src})
        for cid in ['candidate-fixture','control-fixture']:r.register_eligible(cid,gid)
    originals={}
    for i,candidate_p,control_p in [(1,.6,.4),(2,.6,.4),(3,None,.6)]:
        for cid,p in [('candidate-fixture',candidate_p),('control-fixture',control_p)]:
            if p is None:continue
            d={'cohort_id':cid,'game_id':'fixture-game:'+str(i),'home_id':'fixture-home:'+str(i),'away_id':'fixture-away:'+str(i),'model_id':cid,'model_version':'synthetic-v1','model_artifact_sha256':sha({'fixture':True,'model':cid}),'feature_manifest_sha256':sha({'fixture':True,'game':i}),'cutoff_at':'2027-01-01T11:00Z','p_home':p,'p_away':1-p,'input_validation_status':'verified','missingness_status':'complete','source_observations':[{'observation_id':'fixture-source:1','first_observed_at':'2027-01-01T09:00Z','sha256':rawhash}]}
            originals[(cid,i)]=r.record_prediction(d)
    r.record_block({'cohort_id':'candidate-fixture','game_id':'fixture-game:3','reason':'missing prior-shot history','details':{'fixture':True}})
    clock.value='2027-01-01T11:30Z'
    for (cid,i),old in originals.items():
        if i==3:continue
        d={k:old[k] for k in ['cohort_id','game_id','home_id','away_id','model_id','model_version','model_artifact_sha256','feature_manifest_sha256','p_home','p_away','input_validation_status','missingness_status','source_observations']}
        p={('candidate-fixture',1):.55,('control-fixture',1):.45,('candidate-fixture',2):.65,('control-fixture',2):.3}[(cid,i)]
        d.update(cutoff_at='2027-01-01T12:00Z',p_home=p,p_away=1-p,previous_prediction_id=old['prediction_id']);r.record_prediction(d)
    clock.value='2027-01-01T20:00Z'
    for i,hs,away in [(1,2,1),(2,3,1),(3,2,1)]:
        r.grade('fixture-game:'+str(i),{'home_id':'fixture-home:'+str(i),'away_id':'fixture-away:'+str(i),'status':'final','home_score':hs,'away_score':away,'identity_status':'verified','source':src})
    # Correct game2 to an away win, preserving the previous result and predictions.
    correction={'fixture':True,'game':2,'official_corrected_score':[1,3]};b=json.dumps(correction,sort_keys=True).encode();(DATA/'synthetic_correction.json').write_bytes(b)
    r.grade('fixture-game:2',{'home_id':'fixture-home:2','away_id':'fixture-away:2','status':'final','home_score':1,'away_score':3,'identity_status':'verified','source':{'url':'https://fixture.invalid/correction','sha256':hashlib.sha256(b).hexdigest()},'correction_reason':'synthetic official score correction','correction_evidence':'synthetic_correction.json'})
    snapshot=r.export_snapshot()
    with (OUT/'fixture_snapshot_v1.json').open('x') as f:json.dump(snapshot,f,indent=2);f.write('\n')
    receipt={'classification':'synthetic_fixture_only','registry_schema':snapshot['schema'],'activation_enabled':False,'store_path':str(r.path),'store_sha256':hashlib.sha256(r.path.read_bytes()).hexdigest(),'counts':{k:len(snapshot[k]) for k in ['cohorts','schedules','eligible_games','predictions','blocks','grades']},'no_real_prospective_predictions':True,'expected_candidate_prediction_games':2,'expected_candidate_eligible_games':4,'expected_candidate_coverage':.5,'expected_control_prediction_games':3,'expected_control_coverage':.75,'final_result_corrections':1}
    with (OUT/'fixture_smoke_v1.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
    print(json.dumps(receipt,indent=2))
if __name__=='__main__':run()
