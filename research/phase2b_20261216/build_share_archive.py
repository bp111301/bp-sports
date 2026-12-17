"""Immutable Phase2B review packet; large/raw/restricted provider payloads stay local."""
from pathlib import Path
import json,hashlib,zipfile,re
ROOT=Path(__file__).resolve().parents[2];REPORT=ROOT/'reports/bp_sports_2_0_phase2b';OUT=REPORT/'B.P._Sports_2.0_Phase_2B_Data_Review.zip'
REQUIRED=['EXECUTIVE_SUMMARY','DATA_PROVIDER_REGISTRY','SOURCE_ACCESS_AND_LICENSING','NHL_DATA_ACQUISITION','NBA_DATA_ACQUISITION','CFB_DATA_ACQUISITION','NFL_DATA_ACQUISITION','CBB_DATA_ACQUISITION','FEATURE_INVENTORY','DATA_COVERAGE_REPORT','DATA_QUALITY_REPORT','POINT_IN_TIME_ARCHITECTURE','FEATURE_ENGINEERING_REPORT','LEAKAGE_PREVENTION_REPORT','PROSPECTIVE_CAPTURE_PLAN','STORAGE_AND_RESOURCE_REPORT','FEATURE_READINESS_MATRIX','PRESERVATION_VERIFICATION','TEST_RESULTS','REMAINING_LIMITATIONS','PHASE_2C_HANDOFF','REPRODUCE']
def sha(raw):return hashlib.sha256(raw).hexdigest()
def run():
    if OUT.exists():raise FileExistsError('choose a new archive version; do not overwrite a published review')
    files=[]
    for base in [REPORT,ROOT/'research/phase2b_20261216']:
        for p in base.rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts or p.suffix=='.zip' or p.name in ['artifact_catalog.json','share_archive_validation.json']:continue
            if p.suffix in ['.md','.json','.csv','.txt','.py']:files.append(p)
    files.extend((ROOT/'tests').glob('test_phase2b*.py'));files=sorted(set(files))
    secrets=[]
    for p in files:
        if p.stat().st_size>2_000_000:raise ValueError('unexpected large review payload '+str(p))
        if re.search(rb'(github_pat_[A-Za-z0-9_]{15,}|ghp_[A-Za-z0-9]{15,}|-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----)',p.read_bytes()):secrets.append(str(p))
    assert not secrets,secrets
    entries={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in files}
    catalog={'files':[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':entries[str(p.relative_to(ROOT))]} for p in files],'scope':'new Phase2B code/reports/compact evidence/tests before publication metadata; excludes raw local cache, model binaries and self/ZIP hashes','secret_pattern_findings':secrets}
    (REPORT/'evidence/artifact_catalog.json').write_text(json.dumps(catalog,indent=2)+'\n');files.append(REPORT/'evidence/artifact_catalog.json');entries[str(files[-1].relative_to(ROOT))]=sha(files[-1].read_bytes())
    with zipfile.ZipFile(OUT,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in files:z.write(p,str(p.relative_to(ROOT)))
        z.writestr('CONTENTS_SHA256.json',json.dumps(entries,indent=2)+'\n')
    with zipfile.ZipFile(OUT) as z:
        assert z.testzip() is None
        manifest=json.loads(z.read('CONTENTS_SHA256.json'));assert all(sha(z.read(k))==v for k,v in manifest.items())
        assert all(any(n.endswith('/'+r+'.md') for n in z.namelist()) for r in REQUIRED)
        assert not any(n.endswith(('.parquet','.sqlite','.pdf','.html','.raw','.joblib')) for n in z.namelist())
    result={'archive':str(OUT.relative_to(ROOT)),'bytes':OUT.stat().st_size,'sha256':sha(OUT.read_bytes()),'entries':len(entries)+1,'all_22_reports_present':True,'crc_and_all_content_hashes_passed':True,'raw_large_restricted_payloads_excluded':True,'secrets_pattern_findings':secrets,'scope':'permitted compact derived evidence/code/manifests only; raw files remain local'}
    (REPORT/'evidence/share_archive_validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':run()
