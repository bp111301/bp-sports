"""Final administrative reports from measured test/preservation evidence."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[2];P=ROOT/'reports/bp_sports_2_0_phase2c';E=P/'evidence'
def md(n,s):
 with (P/(n+'.md')).open('x') as f:f.write(s.strip()+'\n')
def run():
 # Review correction only: NHL goalie did not pass the preregistered validation rule.
 old=E/'consolidated_v1/candidate_qualification.json';q=json.loads(old.read_text());q['gate_a_research_leads'].remove('NHL team goalie exploratory fallback');q['annotation']='NHL goalie evaluation improvement is retained as an unselected result; validation failed, so no follow-up lead is selected from evaluation.'
 with (E/'consolidated_v1/candidate_qualification_v2.json').open('x') as f:json.dump(q,f,indent=2);f.write('\n')
 (E/'consolidated_v1/ANNOTATION.md').write_text('Authoritative qualification: candidate_qualification_v2.json. Initial v1 listed an exploratory NHL goalie lead too broadly; that family failed the validation retention rule. No model, probability, metric or experiment changed. Original qualification receipt remains preserved.\n')
 p=P/'CHALLENGER_QUALIFICATION.md';p.write_text(p.read_text().replace('NHL independent shot-quality/team-goalie histories','NHL independent shot-quality history')+'\nUse candidate_qualification_v2.json; the earlier receipt is retained with a correction annotation. NHL team-goalie evaluation improvement was not validation-selected.\n')
 p=P/'EXECUTIVE_SUMMARY.md';p.write_text(p.read_text().replace('Team-level goalie history is an exploratory lead; actual target starters were never used.','Team-level goalie history improved in evaluation but failed validation selection; actual target starters were never used.'))
 # Compact verified test logs.
 (E/'tests').mkdir(exist_ok=False)
 for src,name in [('/workspace/phase2c-main-tests.log','main.txt'),('/workspace/phase2c-legacy-tests.log','legacy.txt')]:shutil.copyfile(src,E/'tests'/name)
 main=(E/'tests/main.txt').read_text();legacy=(E/'tests/legacy.txt').read_text();assert '535 passed' in main and '46 passed' in legacy
 setup=json.loads((E/'preservation/regression_setup_v1.json').read_text());checks=[]
 for p,h in setup['source_file_hashes'].items():
  current=hashlib.sha256((ROOT/p).read_bytes()).hexdigest();checks.append({'path':p,'tested_sha256':h,'current_sha256':current,'match':current==h})
 changed=[v['path'] for v in checks if not v['match']];assert set(changed)<= {'research/phase2c_20261217/build_review_archive.py','research/phase2c_20261217/consolidate.py'},changed
 evidence={'main_passed':535,'main_warnings':9,'main_seconds':24.94,'legacy_passed':46,'legacy_seconds':1.73,'new_tests':58,'inherited_main_baseline':477,'source_checks':checks,'post_suite_changes':changed,'note':'Only report/archive helpers may change after suite; model/feature/capture/governance source hashes match scratch. New report/plot helpers exercised separately. Frozen bundle/legacy fixtures restored only in isolated scratch.'}
 with (E/'tests/final_results_v1.json').open('x') as f:json.dump(evidence,f,indent=2);f.write('\n')
 md('TEST_RESULTS',f'''# Test results

**535 main tests passed**, with nine inherited pandas warnings, in 24.94 seconds. **46 legacy research tests passed** in 1.73 seconds. No failing check was bypassed.

The 477-test Phase 2B baseline is retained with 58 new guards: NHL 14, NBA 10, football 11, CBB 10, capture 8, governance 5. These cover chronology, source-age and learner boundaries, target participants/outcomes, prior rosters/goalies, opponent updates, missing/stale inputs, calibration separation, immutable outputs, exact frozen JSON replay, observation capture/deduplication and specification integrity.

The suite ran in `/workspace/phase2c-regression-20261217-v1`. Frozen NFL bundle fragments were decoded and archived legacy fixtures copied unchanged only in scratch. Production artifacts and historical evaluations were not regenerated. Tests/source hashes and exact setup commands are in evidence/preservation/regression_setup_v1.json and evidence/tests/final_results_v1.json. Model/feature/capture/governance code matches the tested scratch. Administrative plot/report/archive helpers were exercised separately; no unnecessary rerun of the full suite was required for prose changes.

Independent saved-weight replay matched all NBA game-model predictions, all five CBB models, NHL serialized logistic models and football models within 1e-12. Sport evidence records limitations for nonserialized exploratory models. Real capture validation retained 78 observations, verified raw hashes, and unchanged replay added zero records with byte-identical SQLite. This is source-contract verification, not model qualification.

Input verification passed 964 references across 702 files. Fresh six-branch closing preservation passed for 325 artifact entries, 25 ledger paths and all 3,524 inherited files, including 195 Phase 2A entries and 216 Phase 2B additions. Existing legitimate production appends remain intact.

The review PR is stacked on the research branch. Existing main-only CI triggers may list no automated checks; local passing tests must not be represented as GitHub CI execution. No merge, production deployment or hosted challenger verification occurred.
''')
 cal=json.loads((E/'consolidated_v1/raw_calibrated_summary_v1.json').read_text());table='| Sport | Raw Brier | Calibrated Brier | Raw log loss | Calibrated log loss |\n|---|---:|---:|---:|---:|\n'
 for s in ['NHL','NBA','NFL','CFB','CBB']:
  r=next(x for x in cal if x['sport']==s and x['series']=='Candidate raw');c=next(x for x in cal if x['sport']==s and x['series']=='Candidate calibrated');table+=f"| {s} | {r['brier']:.5f} | {c['brier']:.5f} | {r['log_loss']:.5f} | {c['log_loss']:.5f} |\n"
 md('CONFIDENCE_CALIBRATION','# Confidence calibration\n\nSeparate chronological calibration blocks fitted fixed regularized Platt transformations. Raw probabilities and calibration parameters are preserved independently. Calibration is not selected from evaluation performance and cannot repair invalid inputs. Isotonic/beta searches were not justified by these constrained samples.\n\n'+table+'''\nThese are the same representative families as BASELINE_COMPARISON; NBA pools both nonoverlapping evaluation folds. All variants, controls, calibration slope/intercept diagnostics, ECE definitions, confidence bucket counts and weekly paired intervals remain in sport JSON. ECE differs across source reports (probability versus winner-confidence bins), so values are not ranked as a common metric. Evaluation-fitted slope/intercept are descriptive diagnostics only, never applied transformations.

NHL Platt calibration was harmful for every team model, including shot-quality accuracy falling to 39.08%; retain the failure and raw model rather than deploy the transformation. NBA calibration helps some older results but harms later probability quality. CFB's separate control/counts factorial fails to show QB proper-score value beyond calibration. CBB calibration improves some raw score biases but does not make its preselected opponent model a qualified winner. Small, shifting calibration windows remain a risk.

![Reliability](figures/reliability.png)

Standalone figure: figures/reliability.pdf. Exact ten-bin counts and observed rates: evidence/consolidated_v1/reliability_bins_v1.json. Curves contain noisy small bins and no cluster-adjusted error bars; paired intervals are in the numerical reports. These are development reliability curves, not prospective validation.
''')
 md('MISSINGNESS_ROBUSTNESS','''# Missingness and robustness

No unavailable source is silently treated as healthy, a confirmed starter, zero team strength or a verified neutral venue. Historical source missingness remains separate from evaluated prediction coverage. All scheduled/declared records and exclusions remain visible.

NHL exercises absent geometry/manpower/goalie information, stale input, invalid identity and Seattle-style outlier inputs. Predictions remain finite in tested scenarios, but model-imputed fallbacks are not reliable live recovery; no Gate B claim follows. Goalie identity is never supplied from actual target starters. NBA tests all-null/stale player profiles with training-only imputation and indicators, plus exact identity rejection; availability and causal replacement impact remain blocked. NFL/CFB test all-missing advanced-family fallback, stale/unknown age and invalid identity. These are bounded simulations rather than observed production failures. CBB's source guards block invalid identity and unknown/stale freshness; zero labeled-home-effect sensitivity is not proof of venue classification.

Canonical evidence: nhl/v4/robustness.json and input_guard_validation.json; nba/results_v3.json robustness and final assessment; football/run_v2/results.json and independent_audit_v1.json; cbb/v2/robustness.json and strata.json. Source freshness is unknown historically, and a single current API smoke does not establish a continuous freshness SLO.

Prediction coverage is 174/174 NHL development games after declared split/guard policies, 1,231/1,231 per NBA fold, 90/90 NFL, 152/152 CFB completed regular evaluation targets and 2,243/2,243 CBB mixed-provider evaluation games. This is conditional model coverage, not sport-wide live coverage. NHL's 22 guard-day games, CFB's 11 playoff targets and one canceled regular event are disclosed separately. CBB historical D1/venue affiliation remains unverified. No difficult case is silently removed to increase reported accuracy.
''')
 md('REPRODUCE','''# Reproduce Phase 2C

Branch `research/bp-sports-2-phase2c` inherits Phase 2B `61938685bc7c41e6964d2322de85dbae380551db`. Preparation protocol commit: `0fb667b0a`. Later exact source/publication commits are recorded in the implementation progress file and review PR.

Use isolated Python 3.12 and research/phase2c_20261217/requirements-research.txt. Runtime is CPU Linux x86_64, not Apple Silicon. Set OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1 and MKL_NUM_THREADS=1. All production dependencies remain unchanged. Plotting adds only isolated research matplotlib dependencies; full versions are in evidence/dependencies_v2.json.

Verify inherited inputs read-only with research.phase2b_20261216.validate_data.validate(); do not invoke its CLI to overwrite old evidence. Bulk cached source data remains under `/workspace/bp-phase2b-data`; new features/capture under `/workspace/bp-phase2c-data`. Raw provider bodies, shot tables, Parquet, databases and exploratory binary models are excluded from Git and the ZIP. Manifests declare exact absolute local paths and hashes. Missing local data or rights are a real reproduction blocker; do not fabricate inputs or re-download restricted sources.

Canonical research: NHL evidence/nhl/v4 with nhl_research.py and retained source/protocol versions; NBA results_v3.json / profiles_v3 / nba.py plus nba_replay.py; football/run_v2 with football/research.py and safeguards.py; CBB physical v2 with cbb.py and unchanged logical protocol v1. Run entry points from the research checkout only after reading the source's CLI/protocol and choosing NEW output versions. Existing immutable output directories refuse replacement. The saved JSON model/replay utilities can check probabilities without retraining. Do not recompute earlier feature estimates using future fitted weights.

Capture is manual only: `python -m research.phase2c_20261217.capture.poll --help`. Canonical normalized store is capture_v2; original capture_v1 is retained. Replaying cached observations requires no new network request. Approved single polls use reviewed permitted endpoints and new actual observation clocks; never backdate clocks or infer historical publication from HTTP metadata. Disabled configurations are outside workflows.

For regression, use `python -m research.phase2c_20261217.preservation prepare-regression --scratch NEW_PATH --output NEW_SETUP_JSON`; execute both exact returned commands in scratch. The helper restores the frozen bundle and unchanged legacy fixtures only there. Fresh six-branch preservation uses the explicit fetch in the preservation report, then `preservation closing --output NEW_JSON`.

Consolidation reads existing saved predictions and does not train; consolidate.py and plot_review.py require new output locations/clean reproduction copies because existing review outputs are immutable. Canonical qualification is candidate_qualification_v2.json; v1's overly broad NHL goalie lead is preserved with an annotation. Package with build_review_archive.py only when no archive exists. Internal CONTENTS_SHA256 and external catalog validate the compact review packet. Publication metadata and implementation progress are outside the prepublication archive snapshot.

No command in this research should merge production, activate schedules, promote a candidate or modify frozen/historical records. Any future activation is a separate reviewed action.
''')
 print('Final reports and test attestation written')
if __name__=='__main__':run()
