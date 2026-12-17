"""Publish an immutable compact Phase 2C review packet; never include raw caches."""
from pathlib import Path
import hashlib,json,re,zipfile
ROOT=Path(__file__).resolve().parents[2]
REPORT=ROOT/'reports/bp_sports_2_0_phase2c'
REQUIRED='EXECUTIVE_SUMMARY RESEARCH_METHODOLOGY BASELINE_COMPARISON NHL_SHOT_QUALITY_RESEARCH NHL_CHALLENGER_RESEARCH NBA_PLAYER_IMPACT_RESEARCH NFL_QB_LINE_RESEARCH CFB_QB_EFFICIENCY_RESEARCH CBB_ADVANCED_EFFICIENCY_RESEARCH FEATURE_ABLATION_REPORT CONFIDENCE_CALIBRATION MISSINGNESS_ROBUSTNESS EXPERIMENT_REGISTRY CHALLENGER_QUALIFICATION PROSPECTIVE_CAPTURE_IMPLEMENTATION PROSPECTIVE_VALIDATION_PLAN SHADOW_TESTING_PROPOSAL PRESERVATION_VERIFICATION TEST_RESULTS REMAINING_LIMITATIONS PHASE_2D_HANDOFF REPRODUCE'.split()
def sha(b):return hashlib.sha256(b).hexdigest()
def build():
    out=REPORT/'B.P._Sports_2.0_Phase_2C_Research_Review.zip'
    if out.exists():raise FileExistsError('publish a new version instead of overwriting review evidence')
    for name in REQUIRED:
        if not (REPORT/(name+'.md')).is_file():raise FileNotFoundError(name)
    files=[]
    for base in [REPORT,ROOT/'research/phase2c_20261217']:
        for p in base.rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts or p.name in ['artifact_catalog.json','share_archive_validation.json','publication_status.json']:continue
            if p.suffix not in ['.md','.json','.csv','.txt','.py','.png','.svg'] and not(p.suffix=='.pdf' and p.parent.name=='figures'):continue
            if p.stat().st_size>8_000_000:raise ValueError('unexpected large compact artifact '+str(p))
            if re.search(rb'(github_pat_[A-Za-z0-9_]{15,}|ghp_[A-Za-z0-9]{15,}|-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----)',p.read_bytes()):raise ValueError('credential pattern '+str(p))
            files.append(p)
    files.extend((ROOT/'tests').glob('test_phase2c*.py'));files=sorted(set(files))
    entries={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in files}
    catalog={'scope':'Phase2C compact reports/reproducibility/derived predictions and research weights only; no raw source payloads; excludes archive self hashes and later publication metadata','files':[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':entries[str(p.relative_to(ROOT))]} for p in files]}
    p=REPORT/'evidence/artifact_catalog.json'
    with p.open('x') as f:json.dump(catalog,f,indent=2);f.write('\n')
    files.append(p);entries[str(p.relative_to(ROOT))]=sha(p.read_bytes())
    with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in files:z.write(p,str(p.relative_to(ROOT)))
        z.writestr('CONTENTS_SHA256.json',json.dumps(entries,indent=2)+'\n')
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        assert all(sha(z.read(p))==s for p,s in entries.items())
        assert not any(n.endswith(('.parquet','.sqlite','.html','.joblib','.raw')) for n in z.namelist())
    result={'archive':str(out.relative_to(ROOT)),'sha256':sha(out.read_bytes()),'bytes':out.stat().st_size,'entries':len(entries)+1,'required_reports':len(REQUIRED),'all_reports_present':True,'crc_and_internal_hashes_passed':True,'secret_pattern_findings':[],'large_raw_restricted_payloads_included':False}
    with (REPORT/'evidence/share_archive_validation.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':build()
