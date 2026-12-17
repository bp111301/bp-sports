from datetime import datetime,timedelta,timezone
import hashlib,json
import pytest
from research.phase2d_20261217.observations import ObservationArchive
from research.phase2d_20261217.binding import resolve_observations,record_prediction_from_archive

def fixture(tmp_path):
 approved=tmp_path/'approved';a=ObservationArchive(approved/'capture',approved_root=approved)
 r={'canonical_entity_id':'NBA:source:1','provider_entity_id':'1','event_id':'game:1','feature_id':'reported_status','feature_value':'Out','event_time':'2030-01-01T00:00:00Z','effective_time':None,'publication_time':None,'revision_time':None,'source_version':'fixture-v1','data_quality_status':'limited','identity_validation_status':'verified','missingness_reason':None,'transformation_version':'fixture-v1','evidence_class':'verified_point_in_time','publication_evidence':None,'reconstruction_basis':None,'data_kind':'announcement','sport':'NBA'}
 a.record_poll(b'{"status":"Out"}',[r],source_id='fixture',source_url='https://example.org/status')
 row=a.observations()[0];request={k:row[k] for k in ['observation_id','source_id','canonical_entity_id','feature_id','event_id']}
 return a,approved,row,request

def test_readonly_binding_verifies_actual_capture_and_raw_hash(tmp_path):
 a,approved,row,r=fixture(tmp_path);db=a.root/'observations.sqlite';before=hashlib.sha256(db.read_bytes()).hexdigest()
 refs=resolve_observations(a.root,[r],datetime.now(timezone.utc).isoformat(),approved_root=approved)
 assert refs[0]['sha256']==row['raw_payload_hash'];assert refs[0]['publication_at'] is None
 assert hashlib.sha256(db.read_bytes()).hexdigest()==before

def test_future_knowledge_and_wrong_game_or_feature_are_blocked(tmp_path):
 a,approved,row,r=fixture(tmp_path);cutoff=(datetime.fromisoformat(row['first_observed_time'])-timedelta(seconds=1)).isoformat()
 with pytest.raises(ValueError,match='not eligible'):resolve_observations(a.root,[r],cutoff,approved_root=approved)
 r['event_id']='other-game'
 with pytest.raises(ValueError,match='mismatch'):resolve_observations(a.root,[r],datetime.now(timezone.utc).isoformat(),approved_root=approved)

def test_missing_or_corrupted_evidence_cannot_be_self_attested(tmp_path):
 a,approved,row,r=fixture(tmp_path);h=row['raw_payload_hash'];(a.root/'raw'/h[:2]/h).write_bytes(b'corrupt')
 with pytest.raises(ValueError,match='corrupted'):resolve_observations(a.root,[r],datetime.now(timezone.utc).isoformat(),approved_root=approved)
 with pytest.raises(ValueError,match='must come from resolver'):record_prediction_from_archive(None,{'source_observations':[]},[],a.root)

def test_capture_to_registry_binding_uses_saved_observation_without_self_attestation(tmp_path):
 from research.phase2d_20261217.registry import Registry
 a,approved,row,request=fixture(tmp_path)
 reg=Registry(tmp_path/'fixture.sqlite',mode='fixture',clock=lambda:datetime.now(timezone.utc))
 reg.create_cohort({'cohort_id':'c','sport':'NBA','model_id':'fixture-model','model_version':'v1','model_artifact_sha256':'a'*64,'activation_approved':False})
 reg.observe_game({'game_id':'game:1','sport':'NBA','home_id':'home','away_id':'away','identity_status':'verified','scheduled_start':'2030-01-01T00:00:00Z','status':'pre','source':{'url':'https://example.org/schedule','sha256':'b'*64}})
 reg.register_eligible('c','game:1')
 record={'cohort_id':'c','game_id':'game:1','model_id':'fixture-model','model_version':'v1','home_id':'home','away_id':'away','model_artifact_sha256':'a'*64,'feature_manifest_sha256':'c'*64,'p_home':.6,'p_away':.4,'cutoff_at':(datetime.now(timezone.utc)+timedelta(minutes=1)).isoformat(),'input_validation_status':'verified','missingness_status':'complete'}
 saved=record_prediction_from_archive(reg,record,[request],a.root,approved_root=approved)
 assert saved['classification']=='fixture'
 assert saved['source_observations'][0]['observation_id']==row['observation_id']
 assert len(reg.export_snapshot()['predictions'])==1
