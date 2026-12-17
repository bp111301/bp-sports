from datetime import datetime,timezone
import hashlib,json,time
import pytest
from research.phase2d_20261217.observations import ObservationArchive
from research.phase2d_20261217.freshness import freshness_snapshot

def test_unchanged_poll_refreshes_receipt_age_without_semantic_clock_rewrite(tmp_path):
 a=ObservationArchive(tmp_path/'approved'/'capture',approved_root=tmp_path/'approved')
 r={'canonical_entity_id':'NBA:p:1','provider_entity_id':'1','event_id':None,'feature_id':'status','feature_value':'Unknown','event_time':None,'effective_time':None,'publication_time':None,'revision_time':None,'source_version':'fixture','data_quality_status':'limited','identity_validation_status':'verified','missingness_reason':None,'transformation_version':'fixture','evidence_class':'verified_point_in_time','publication_evidence':None,'reconstruction_basis':None,'data_kind':'announcement','sport':'NBA'}
 first=a.record_poll(b'{}',[r],source_id='fixture',source_url='https://example.org/');old=a.observations();second=a.record_poll(b'{}',[r],source_id='fixture',source_url='https://example.org/');assert second['changed_count']==0
 a.record_poll(None,[],source_id='fixture',source_url='https://example.org/',http_status=429,failure_reason='rate_limited')
 db=a.root/'observations.sqlite';before=hashlib.sha256(db.read_bytes()).hexdigest();report=freshness_snapshot(a.root,datetime.now(timezone.utc).isoformat())
 assert report['sources'][0]['latest_http_status']==429
 assert report['sources'][0]['last_successful_validated_poll_at']==a.receipts()[1]['acquisition_time']
 assert a.observations()==old and hashlib.sha256(db.read_bytes()).hexdigest()==before

def test_future_polls_not_used_and_tampered_receipt_rejects(tmp_path):
 a=ObservationArchive(tmp_path/'approved'/'capture',approved_root=tmp_path/'approved');a.record_poll(b'{}',[],source_id='fixture',source_url='https://example.org/')
 assert freshness_snapshot(a.root,'2000-01-01T00:00:00Z')['sources']==[]
 p=next((a.root/'poll_receipts').glob('*.json'));p.write_text('{}')
 with pytest.raises(ValueError,match='corrupted'):freshness_snapshot(a.root,datetime.now(timezone.utc).isoformat())
