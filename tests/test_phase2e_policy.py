import json
from pathlib import Path
import pytest
from research.phase2e_20261217.policy import SourceApprovalRegistry,PolicyDenied,DEFAULT_REGISTRY

def config():return {'source_id':'nflverse_release_metadata','url':'https://api.github.com/repos/nflverse/nflverse-data/releases/tags/player_stats','fields':['release_id','tag_name','asset_name','asset_digest','attribution'],'private_storage':True,'retention_days':30,'interval_seconds':43200,'max_requests_day':2,'shared_request_budget_key':'nflverse_metadata_pilot','shared_max_requests_day':2}

def test_only_narrow_metadata_scope_is_approved_not_sports_tables():
 r=SourceApprovalRegistry();result=r.gate(config())
 assert result['allowed'] and result['retain_raw_allowed']
 assert result['max_requests_day']==2 and 'CC-BY-4.0' in result['attribution']
 for sid in ['nhl_official','nba_injuries','nfl_official_injuries','cfb_provider','cbb_provider','nba_official_documents','nws_forecast','nflverse_sports_tables']:
  c=dict(config(),source_id=sid)
  assert r.gate(c)['allowed'] is False
  assert r.gate(c,mode='bounded_manual')['allowed'] is False

def test_user_or_http_success_does_not_create_source_rights():
 r=SourceApprovalRegistry();c=dict(config(),source_id='nhl_official',owner_approved=True,http_status=200,robots_allowed=True)
 assert not r.gate(c)['allowed']
 with pytest.raises(PolicyDenied):r.require(c)

def test_endpoint_host_path_query_credentials_and_traversal_scope_enforced():
 r=SourceApprovalRegistry()
 urls=['http://api.github.com/repos/nflverse/nflverse-data/releases/tags/player_stats','https://api.github.com.evil.example/repos/nflverse/nflverse-data/releases/tags/player_stats','https://api.github.com/repos/nflverse/nflverse-data/releases/download/player_stats.csv','https://api.github.com/repos/nflverse/nflverse-data/releases/tags/player_stats?token=secret','https://user:secret@api.github.com/repos/nflverse/nflverse-data/releases/tags/player_stats','https://api.github.com:444/repos/nflverse/nflverse-data/releases/tags/player_stats','https://api.github.com/repos/nflverse/nflverse-data/releases/tags/../player_stats','https://api.github.com/repos/nflverse/nflverse-data/releases/tags/%2e%2e/player_stats']
 for url in urls:assert not r.gate(dict(config(),url=url))['allowed'],url

def test_fields_private_retention_and_rate_limits_enforced():
 r=SourceApprovalRegistry()
 for update in [{'fields':['passing_yards']},{'fields':[]},{'fields':'release_id'},{'private_storage':False},{'retention_days':0},{'retention_days':True},{'interval_seconds':1},{'max_requests_day':3},{'max_requests_day':True}]:assert not r.gate(dict(config(),**update))['allowed'],update

def test_unknown_sources_or_collection_modes_default_deny():
 r=SourceApprovalRegistry()
 assert not r.gate(dict(config(),source_id='new_provider'))['allowed']
 assert not r.gate(config(),mode='human_document_review')['allowed']
 assert not r.gate(None)['allowed']

def test_registry_cannot_approve_from_robots_or_missing_automation_evidence(tmp_path):
 doc=json.loads(DEFAULT_REGISTRY.read_text());meta=next(x for x in doc['sources'] if x['source_id']=='nflverse_release_metadata');meta['permission_basis']='http200_and_robots'
 p=tmp_path/'bad.json';p.write_text(json.dumps(doc))
 with pytest.raises(ValueError,match='not a source permission'):SourceApprovalRegistry(p)
 meta['permission_basis']='explicit_public_data_license';meta['automation_permission_verified']=False;p.write_text(json.dumps(doc))
 with pytest.raises(ValueError,match='automation evidence'):SourceApprovalRegistry(p)

def test_duplicate_policy_ids_reject_ambiguous_approval(tmp_path):
 doc=json.loads(DEFAULT_REGISTRY.read_text());doc['sources'].append(doc['sources'][0]);p=tmp_path/'bad.json';p.write_text(json.dumps(doc))
 with pytest.raises(ValueError,match='duplicate'):SourceApprovalRegistry(p)

def release_fixture():
 return {'id':1,'tag_name':'player_stats','published_at':'2020-01-01T00:00:00Z','updated_at':'2026-01-01T00:00:00Z','author':{'login':'not-retained'},'body':'not-retained','assets':[{'name':'player_stats_2026.csv','size':123,'updated_at':'2026-01-01T00:00:00Z','digest':'sha256:'+'a'*64,'browser_download_url':'https://example.org/do-not-follow','uploader':{'login':'not-retained'}}]}

def test_metadata_normalizer_retains_only_approved_values_and_never_sports_or_profiles():
 from research.phase2e_20261217.policy.metadata import normalize_release_metadata
 r=normalize_release_metadata(release_fixture(),observed_at='2026-12-17T00:00:00Z')
 value=r['records'][0]['value'];allowed=SourceApprovalRegistry().sources['nflverse_release_metadata']['allowed_retained_fields']
 assert set(value)<=set(allowed)
 assert 'author' not in value and 'browser_download_url' not in value and 'body' not in value
 assert r['records'][0]['publication_time'] is None and r['model_input_eligibility'] is False

def test_metadata_normalizer_does_not_fabricate_digest_or_publication():
 from research.phase2e_20261217.policy.metadata import normalize_release_metadata
 p=release_fixture();p['assets'][0]['digest']=None;p['updated_at']='2099-01-01T00:00:00Z'
 r=normalize_release_metadata(p,observed_at='2026-12-17T00:00:00Z')
 assert r['warnings'] and r['records'][0]['missingness_reason']=='provider_digest_unavailable'
 assert r['records'][0]['publication_time'] is None
 p['assets']=[];r=normalize_release_metadata(p,observed_at='2026-12-17T00:00:00Z');assert r['records'][0]['value']['asset_count']==0

def test_metadata_normalizer_rejects_wrong_release_or_ambiguous_assets():
 from research.phase2e_20261217.policy.metadata import normalize_release_metadata
 p=release_fixture();p['tag_name']='injuries'
 with pytest.raises(ValueError,match='identity'):normalize_release_metadata(p)
 p=release_fixture();p['assets'].append(p['assets'][0])
 with pytest.raises(ValueError,match='duplicate'):normalize_release_metadata(p)
 p=release_fixture();p['assets'][0]['name']='../outside'
 with pytest.raises(ValueError,match='name'):normalize_release_metadata(p)

def repository_config():
 return dict(config(),source_id='nflverse_repository_metadata',url='https://api.github.com/repos/nflverse/nflverse-data',fields=['repo_id','full_name','visibility','default_branch','pushed_at','updated_at','archived','license_spdx','attribution'],max_requests_day=1,interval_seconds=86400)

def test_repository_metadata_has_distinct_daily_interval_and_exact_endpoint():
 r=SourceApprovalRegistry();assert r.gate(repository_config())['allowed']
 assert not r.gate(dict(repository_config(),max_requests_day=2))['allowed']
 assert not r.gate(dict(repository_config(),interval_seconds=43200))['allowed']
 assert not r.gate(dict(repository_config(),url='https://api.github.com/repos/nflverse/nflverse-data/releases/tags/player_stats'))['allowed']
 assert not r.gate(dict(repository_config(),fields=['asset_digest']))['allowed']

def test_shared_existing_pilot_budget_is_explicit_and_cannot_be_raised():
 r=SourceApprovalRegistry();c=repository_config();c.pop('shared_request_budget_key')
 assert not r.gate(c)['allowed']
 assert not r.gate(dict(repository_config(),shared_max_requests_day=3))['allowed']
 c=repository_config();c.pop('shared_max_requests_day');c['max_requests_day_global']=2
 assert r.gate(c)['allowed'] and r.gate(c)['shared_max_requests_day']==2
 assert not r.gate(dict(c,shared_max_requests_day=1))['allowed']

def repo_fixture():
 return {'id':123,'full_name':'nflverse/nflverse-data','private':False,'visibility':'public','default_branch':'master','pushed_at':'2026-12-16T00:00:00Z','updated_at':'2026-12-16T00:00:00Z','archived':False,'license':{'spdx_id':'CC-BY-4.0','url':'https://do-not-follow.example/license'},'owner':{'login':'not-retained'},'releases_url':'https://do-not-follow.example/releases'}

def test_repository_normalizer_strips_owner_and_cannot_claim_asset_freshness():
 from research.phase2e_20261217.policy.metadata import normalize_repository_metadata
 out=normalize_repository_metadata(repo_fixture(),observed_at='2026-12-17T00:00:00Z');r=out['records'][0]
 assert set(r['value'])==set(SourceApprovalRegistry().sources['nflverse_repository_metadata']['allowed_retained_fields'])
 assert r['publication_time'] is None and out['model_input_eligibility'] is False
 assert 'does not prove' in out['source_scope'] and 'owner' not in r['value']

def test_repository_normalizer_rejects_wrong_or_private_identity_and_preserves_unknowns():
 from research.phase2e_20261217.policy.metadata import normalize_repository_metadata
 p=repo_fixture();p['private']=True
 with pytest.raises(ValueError,match='public'):normalize_repository_metadata(p)
 p=repo_fixture();p['full_name']='other/repo'
 with pytest.raises(ValueError,match='identity'):normalize_repository_metadata(p)
 p=repo_fixture();p['license']={'spdx_id':'NOASSERTION'};p['pushed_at']='2099-01-01T00:00:00Z'
 out=normalize_repository_metadata(p,observed_at='2026-12-17T00:00:00Z')
 assert out['warnings'] and out['records'][0]['missingness_reason']=='repository_license_identifier_unknown'
 assert out['records'][0]['publication_time'] is None
