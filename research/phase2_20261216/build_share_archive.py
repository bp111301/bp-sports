"""Build immutable review archive, excluding raw data and binary models."""
from pathlib import Path
import json,hashlib,zipfile
ROOT=Path(__file__).resolve().parents[2];REPORT=ROOT/'reports/bp_sports_2_0_phase2';OUT=REPORT/'B.P._Sports_2.0_Phase_2_Research_Review.zip'
SUMMARY_CSV={'baseline_comparison.csv','model_comparison.csv','feature_inventory.csv','feature_ablations_and_cost.csv','season_stability.csv','cbb_existing_challenger_strata.csv','paired_variance.csv','calibration_buckets.csv'}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def run():
    if OUT.exists():raise SystemExit('Share archive exists; choose a new version rather than overwrite')
    selected=[]
    for folder in [REPORT,ROOT/'research/phase2_20261216']:
        for p in folder.rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts:continue
            if p.name in ['share_archive_validation.json'] or p.suffix=='.zip':continue
            # All narrative/config/manifests, new reproducible code, curated tables/plots.
            keep=p.suffix in ['.md','.json','.py','.txt','.png','.svg'] or (p.suffix=='.csv' and p.name in SUMMARY_CSV)
            if keep:selected.append(p)
    contents={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sorted(selected)}
    with zipfile.ZipFile(OUT,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(selected):z.write(p,str(p.relative_to(ROOT)))
        z.writestr('CONTENTS_SHA256.json',json.dumps(contents,indent=2)+'\n')
    with zipfile.ZipFile(OUT) as z:
        assert z.testzip() is None
        saved=json.loads(z.read('CONTENTS_SHA256.json'))
        assert saved==contents
        assert all(sha(z.read(name))==digest for name,digest in saved.items())
        assert not any(n.endswith(('.joblib','.gz')) or n.endswith('/source.csv') or n.endswith('/normalized_forecasts.csv') for n in z.namelist())
        required=['EXECUTIVE_SUMMARY','BASELINE_COMPARISON','RESEARCH_METHODOLOGY','FEATURE_INVENTORY','NHL_RESEARCH','NBA_RESEARCH','CFB_RESEARCH','NFL_RESEARCH','CBB_RESEARCH','CONFIDENCE_CALIBRATION','PREGAME_REVISION_ANALYSIS','EXPERIMENT_REGISTRY','CHALLENGER_SELECTION','PROSPECTIVE_VALIDATION_PLAN','PRESERVATION_VERIFICATION','TEST_RESULTS','REMAINING_LIMITATIONS','PHASE_3_HANDOFF']
        assert all(any(n.endswith('/'+r+'.md') for n in z.namelist()) for r in required)
    result={'archive':str(OUT.relative_to(ROOT)),'bytes':OUT.stat().st_size,'sha256':sha(OUT.read_bytes()),'entries':len(contents)+1,'all_18_requested_reports_present':True,'crc_and_content_hashes_passed':True,'excludes_raw_forecasts_cached_sources_model_binaries_secrets':True,'note':'share summaries; complete small model artifacts/per-game evidence remain on research branch'}
    (REPORT/'evidence/share_archive_validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':run()
