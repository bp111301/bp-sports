"""Immutable compact Phase2D review packet; raw provider bodies stay local."""
from pathlib import Path
import hashlib,json,re,zipfile
ROOT=Path(__file__).resolve().parents[2];REPORT=ROOT/'reports/bp_sports_2_0_phase2d'
REQUIRED='EXECUTIVE_SUMMARY NHL_SHADOW_READINESS LIVE_FEATURE_PARITY SOURCE_COLLECTOR_REGISTRY PROSPECTIVE_DATA_ARCHITECTURE COLLECTOR_VALIDATION WORKFLOW_ACTIVATION_PLAN SHADOW_PREDICTION_REGISTRY PROSPECTIVE_EVALUATION_PROTOCOL PERFORMANCE_MONITORING CANDIDATE_QUALIFICATION STORAGE_AND_RESOURCE_REPORT PRESERVATION_VERIFICATION TEST_RESULTS REMAINING_LIMITATIONS OWNER_APPROVAL_CHECKLIST PHASE_3_HANDOFF ROLLBACK_PLAN REPRODUCE'.split()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def build():
 out=REPORT/'B.P._Sports_2.0_Phase_2D_Readiness_Review.zip'
 if out.exists():raise FileExistsError('publish a new review version, never overwrite')
 for n in REQUIRED:
  if not (REPORT/(n+'.md')).is_file():raise FileNotFoundError(n)
 files=[]
 for base in [REPORT,ROOT/'research/phase2d_20261217']:
  for p in base.rglob('*'):
   if not p.is_file() or '__pycache__' in p.parts or p.name in ['artifact_catalog.json','share_archive_validation.json','publication_status.json']:continue
   if p.suffix not in ['.md','.json','.csv','.txt','.py','.yml','.yaml']:continue
   files.append(p)
 files.extend((ROOT/'tests').glob('test_phase2d*.py'))
 # Exact compact frozen RESEARCH JSON weights/specs, copied read-only for review.
 frozen=ROOT/'reports/bp_sports_2_0_phase2c/evidence/nhl/v4'
 files.extend(frozen/n for n in ['shot_quality_bundle.json','rating_control_bundle.json','geometry_manpower_bundle.json','team_goalie_bundle.json','shot_logistic_weights.json','candidate_specifications.json'])
 files=sorted(set(files));entries={}
 for p in files:
  if p.stat().st_size>4_000_000:raise ValueError('unexpected large compact artifact '+str(p))
  raw=p.read_bytes()
  if re.search(rb'(github_pat_[A-Za-z0-9_]{15,}|ghp_[A-Za-z0-9]{15,}|-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----)',raw):raise ValueError('credential pattern '+str(p))
  entries[str(p.relative_to(ROOT))]=sha(raw)
 catalog={'scope':'Phase2D code/tests/reports/compact derived evidence plus exact prior compact NHL research JSON weights; excludes raw provider HTML/JSON/PDF, extracted text, databases, Parquet, binary models, archive self hashes and later publication metadata','files':[{'path':str(p.relative_to(ROOT)),'sha256':entries[str(p.relative_to(ROOT))],'bytes':p.stat().st_size} for p in files],'credential_pattern_findings':[]}
 cat=REPORT/'evidence/artifact_catalog.json'
 with cat.open('x') as f:json.dump(catalog,f,indent=2);f.write('\n')
 files.append(cat);entries[str(cat.relative_to(ROOT))]=sha(cat.read_bytes())
 with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for p in files:z.write(p,str(p.relative_to(ROOT)))
  z.writestr('CONTENTS_SHA256.json',json.dumps(entries,indent=2)+'\n')
 with zipfile.ZipFile(out) as z:
  assert z.testzip() is None
  assert all(sha(z.read(n))==h for n,h in entries.items())
  assert not any(n.endswith(('.sqlite','.db','.pdf','.html','.parquet','.pkl','.joblib','.raw')) for n in z.namelist())
 result={'archive':str(out.relative_to(ROOT)),'sha256':sha(out.read_bytes()),'bytes':out.stat().st_size,'entries':len(entries)+1,'required_reports':len(REQUIRED),'all_required_reports_present':True,'crc_and_all_internal_hashes_passed':True,'credential_pattern_findings':[],'raw_large_restricted_payloads_included':False,'prior_frozen_research_weights_copied_without_mutation':True}
 with (REPORT/'evidence/share_archive_validation.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__':build()
