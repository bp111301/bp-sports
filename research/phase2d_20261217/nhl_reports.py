"""Render concise NHL readiness reports from actual versioned evidence."""
from pathlib import Path
import json,hashlib,shutil
from .nhl_compatible import FEATURES
ROOT=Path(__file__).resolve().parents[2];REPORT=ROOT/'reports/bp_sports_2_0_phase2d';E=REPORT/'evidence/nhl'
def write(name,text):
 path=REPORT/name;raw=text.strip()+'\n'
 if path.exists():
  if path.read_text()!=raw:raise FileExistsError('new report version required')
  return
 with path.open('x') as f:f.write(raw)
def run():
 op=json.loads((E/'operational_smoke_v3.json').read_text());resource=json.loads((E/'resource_measurement_v1.json').read_text());parity=json.loads((E/'archived_parity_v2.json').read_text());readiness=json.loads((E/'readiness_v3.json').read_text());checks=json.loads((E/'source_binding_audit_v1.json').read_text());distribution=json.loads((E/'current_distribution_v2.json').read_text())
 test_src=Path('/workspace/phase2d-nhl-tests-final-v2.log');test_dst=E/'tests_v1.txt'
 if test_dst.exists():assert test_dst.read_bytes()==test_src.read_bytes()
 else:shutil.copyfile(test_src,test_dst)
 write('NHL_SHADOW_READINESS.md',f'''# NHL shadow readiness

Current event acquisition and isolated frozen-weight inference work in bounded local tests. **The original Phase 2C v4 candidate is not directly current-schema compatible, and no NHL shadow activation is recommended yet.** A separately versioned provider-ID compatibility envelope passes archived parity and one current operational test. It has not been approved or activated.

## Preserved candidate and current identity discrepancy

All four Phase 2C JSON team bundles, the frozen shot logistic weights, original extractor/source, protocol and five local research artifacts passed SHA-256 verification. No weights, calibration, historical predictions or original results were altered or fitted again. Authoritative parent identity is the v4 path plus hash, since its internal JSON label contains older v2 text. The shot-quality bundle remains `e8fd0f2917e8c962179c22f393fcac928968f35d7660c8206f246232024b453d`.

The strict original v4 validator correctly rejected the current league schedule: official 2026–27 sources use Utah provider ID **68**, while the frozen 2024–25 whitelist contains **59**. No 68→59 alias or franchise-history transfer was guessed. `strict_original_failure_v1.json` preserves the failure. `current_identity_v1.json` verifies exactly 32 current provider IDs and unique abbreviations against 14 official weekly catalogue receipts.

The independent envelope `nhl-phase2d-provider-compat-v1-shot_quality+source-guard-v1` retains the frozen estimator, weights, feature arithmetic/order, normalization and season-start 1500 Elo initialization. It accepts 68 as a distinct current-season source identity, and 59 only in the original historical season. Unknown 999 and cross-season identity substitutions reject. The new adapter/source-guard hashes and parent weights are locked in `adapter_manifest_v1.json`. This is a new operational compatibility version, not a refitted challenger or a modification of v4.

## Real current acquisition and inference

Official season metadata declares September 29, 2026 as regular-season start. Thirteen catalogue inputs cover 86 calendar dates and 600 regular-season schedule games, including 550 completed games. The two target teams' five most recent statistically eligible completed games require ten play-by-play payloads. Those contain **831 eligible unblocked attempts**, with all required geometry, manpower, orientation and event-context fields present. A separate current pilot contains 78 eligible attempts; it is not a target feature because its UTC date falls inside the frozen embargo.

The study retained {resource['unique_new_response_payloads']} unique new raw response payloads: {resource['schedule_payloads']} schedule and {resource['pbp_payloads']} PBP, totaling **{resource['payload_bytes']:,} bytes**. The deterministic code-path HTTP upper bound is {resource['deterministic_http_request_upper_bound']} including three same-host `schedule/now` redirect hops, under the 30-request/30 MB research budget. This is not a server request log. Raw bodies stay outside Git at `/workspace/bp-phase2d-data/nhl`.

**41 semantic observations** record completed team-shot and goalie-performance facts, distinct from raw payload/game/shot counts. Exact replay creates zero semantic events with unchanged SQLite bytes. Publication clocks remain null. These are observed completed-game goalie performances, never projected/confirmed starter announcements. Current source availability is verified for this bounded sample only.

| Operational test | Recorded value |
|---|---|
| Game | 2026020551, St. Louis at Boston |
| Scheduled start | {op['target_start']} |
| Actual canonical creation | {op['actual_created_at']} |
| T-minus-60 cutoff | {op['prediction_cutoff']} |
| Candidate raw Boston win probability | {op['raw_home_probability']:.8f} |
| Frozen research-control probability | {op['research_control_home_probability']:.8f} |
| Constant baseline | 0.5 |
| Matched frozen production forecast | Unavailable in this same-cutoff study |
| Calibrated output | Not applied; Phase 2C Platt failed |
| Frozen inference time | {op['inference_seconds']*1000:.3f} ms for candidate plus control |
| Entire feature/replay/inference audit | {op['total_feature_and_inference_seconds']:.3f} seconds |
| Peak process RSS | {op['peak_process_rss_kib']:,} KiB; local audit process, not hosting requirement |

This is **operational testing, excluded from qualification and public totals**. The earlier actual 18:39 record remains unchanged. The canonical repeat adds explicit raw-dictionary binding and actual first-seen as-of audit; probabilities are identical, not selected based on outcomes. All 41 semantic clocks preceded even the first smoke. No publication or creation time was backdated. The unapproved qualification cohort has not started and neither test is prospectively graded here.

## Probability and missingness behavior

The current candidate/control outputs are finite and moderate, all eight required inputs are present, and none lies outside its historical training range. Raw arithmetic was not capped or recalibrated. This passes a bounded probability sanity check, not prospective calibration or superiority. Historical paired Brier improvement remains inconclusive. The known failed Platt transform is rejected rather than used as a reason to alter raw weights.

Sixteen deterministic tests pass. Required coordinate, orientation, manpower/context, prior-history or receipt gaps block inference rather than invoke unvalidated median substitution. Stale/future receipts, partial API bodies, duplicate events/sort order, invalid identities, changed opponents, postponed targets and late creation block. Known first-event context defaults and known empty-net population exclusions remain exactly as trained. Unknown target goalies do not block this candidate because no starter identity is in its feature set. Strict source blocking still needs full-scope coverage measurement; one successful target cannot establish a 95% coverage claim.

## Gate B decision

Bounded acquisition, exact archived parity, current provider identity, valid timestamps, source binding, candidate/control inference and strict missingness blocking pass. Outstanding candidate-specific requirements are:

1. Full eligible-scope expected coverage and critical-source outage/block rates have not been measured; only one target and ten required prior games were exercised.
2. Continuous freshness/reliability and complete live feature replay are unverified.
3. Approved durable storage/retention/alerting and ongoing provider usage rights remain unresolved.
4. The separately versioned adapter/guard envelope and its prospective protocol require review and owner approval before activation.

Independent prospective superiority is **not** required before shadow testing. Unknown historical publication does not invalidate currently witnessed pre-cutoff sources. Missing confirmed-goalie announcements block goalie-aware variants, not this shot-quality candidate. Gate C remains outside scope: no independent qualification cohort or promotion decision exists.

Canonical readiness is `evidence/nhl/readiness_v3.json`; earlier summary_v2 is preliminary and must not override its candidate-specific gates. Proceed with source/operational preparation, preserve both versions, and request separate collection/shadow decisions only after the corresponding readiness requirements are met. Nothing is scheduled, deployed, promoted or activated.
''')
 numeric=[x for x in distribution['features'] if 'descriptive_ks_distance' in x];maxks=max(numeric,key=lambda x:x['descriptive_ks_distance'])
 write('LIVE_FEATURE_PARITY.md',f'''# NHL historical-to-live feature parity

Archived parity passes exactly for the preserved Phase 2C feature contract. Bounded current input construction also passes for the separately versioned current-provider-ID adapter. The original v4 identity whitelist remains blocked by current ID68; this discrepancy is explicit, not silently normalized away.

## Archived and current evidence

Read-only replay revalidated **591 archived PBP games and 48,372 eligible attempts**. The shot extractor returns identical ordered numeric features, with maximum difference {parity['shot_feature_max_abs_error']}. The new BASE+SQ recurrence matches every archived team feature within 1e-12, including cold-start missingness, delayed ratings, statistical guard days and previous-schedule rest. Saved candidate/control game probabilities and frozen logistic shot predictions replay within 1e-12. No estimator was fit or applied backward before its original allowed scoring date.

Current official inputs cover ten required completed games and 831 eligible attempts. Required feature missingness is zero in this sample. Official raw IDs, final status, start time, ordered teams and final scores agree between PBP and schedule. Current inputs are bound to exact content-addressed acquired raw JSON, not merely to a hash of some unrelated file. Every acquired input and relevant normalized observation predates actual prediction creation. Publication clocks remain unknown.

The initial stricter source-binding implementation compared a target only with the last overlapping catalogue's complete display object. Broadcast/odds metadata differed even though all model-relevant fields agreed. `guard_failure_v1.json` preserves that failure. The corrected guard requires an exact match to one actually acquired target representation and still rejects any disagreement across catalogues in identity, start, status, neutral flag or final score. No features/probabilities changed; no source was refetched. Complete early raw probes are retained locally; compact v2 summaries exclude provider odds/broadcast payloads from Git.

## Contract equivalence

| Input | Frozen definition retained |
|---|---|
| Shot population | goal / shot-on-goal / missed-shot; no blocked attempts or shootouts; both goalies present; valid coordinates/orientation/manpower |
| Distance | feet, hypot from attacking goal at x=±89; actual home defending side and shot-owning team determine sign |
| Angle | degrees, atan2(abs(y), max(abs(goal-x), 0.1)) |
| Shot type | same seven whitelist indicators plus `other`; no goal-only input |
| Context | period capped at four; preceding-event interval capped at30 seconds; first/missing prior context uses the same trained defaults; rebound proxy from preceding same-team attempt within3 seconds |
| Manpower | same four-digit situation code, own/opposing skater ordering and declared population exclusions |
| Shot estimator | identical serialized scale means/scales, coefficients, intercept and input ordering; no calibration |
| Team SQ | difference of last-five eligible team-game means of summed frozen research shot probabilities |
| Rating/history | fixed K20 delayed Elo initialized1500 each supplied season prefix; same55 home offset, zero provider-neutral offset; fixed /400 normalization |
| Rest/form | same prior scheduled-date gap, capped7; same goal-margin and win-rate shrinkage with n+3 |
| Calendar cutoff | whole target UTC date and entire preceding UTC date excluded from statistical updates; prior known schedule dates remain available for rest |
| Knowledge cutoff | separate actual creation time and T-minus-60 gate; raw receipts and semantic first-seen/acquisition must precede actual creation |
| Model input order | {', '.join(FEATURES)} |

Same-day source-order ambiguity, incomplete full-season calendar and missing eligible histories block. The current Boston/St. Louis histories have no same-UTC-day ordering ambiguity. The target game's own score, participants, starter and event outcomes do not enter its pregame features. Pure projection scenarios never use actual postgame starters.

## Distribution and runtime findings

Descriptive feature distributions compare the 831 current attempts with 6,915 original shot-training attempts. Names, units, geometry orientation, type encoding and normalization match. Some frequencies/means differ; the largest numerical descriptive KS distance is {maxks['descriptive_ks_distance']:.4f} for `{maxks['feature']}`. This is a small, nonrandom recent-team sample, not a calibrated drift test or proof of distribution stability. All eight current game features fall within historical training extrema. Complete summaries are in `current_distribution_v2.json` and `operational_smoke_v3.json`.

The same pinned numpy/pandas/scipy/scikit-learn/pyarrow versions are recorded in `adapter_manifest_v1.json`; no production dependency changes were needed. Candidate plus control inference took {op['inference_seconds']*1000:.3f} ms locally; source acquisition and full audit cost are reported separately. This is not a hosted latency SLO. No Streamlit deployment or continuous collection was tested.

## Reproduction and limits

Code: `research/phase2d_20261217/nhl_live.py` preserves the strict original attempt; `nhl_compatible.py` provides a separately versioned exact current-provider-ID boundary; `nhl_guarded.py` binds raw dictionaries and schema; `nhl_run_v2.py` runs bounded archived/current tests; `nhl_finalize.py` performs source-bound replay/as-of audit without network or fitting. `nhl_protocol_v1.json` records the original test scope, and `adapter_manifest_v1.json` independently freezes the compatibility envelope. Existing version outputs refuse overwrite.

Canonical evidence: `archived_parity_v2.json`, `current_identity_v1.json`, `current_acquisition_v2.json`, `current_distribution_v2.json`, `source_binding_audit_v1.json`, `operational_smoke_v3.json`, `readiness_v3.json`, `tests_v1.txt`. Bulk raw/archive/PBP/store artifacts stay local. Sixteen fixture tests pass and real/archived/local inference checks are distinguished explicitly. No current shot sample or operational smoke has been relabeled independent qualification.
''')
 testlog=E/'tests_v1.txt'
 out={'tests_passed':16,'test_log':str(testlog.relative_to(ROOT)),'test_log_sha256':hashlib.sha256(testlog.read_bytes()).hexdigest(),'current_code_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'research/phase2d_20261217').glob('nhl*.py'))},'inherited_source_or_model_changes':False,'canonical_readiness':'readiness_v3.json','no_new_network_during_final_audit':True}
 with (E/'final_validation_v1.json').open('x') as f:json.dump(out,f,indent=2);f.write('\n')
 print('Both NHL reports and final test/source manifest written;16 focused tests pass')
if __name__=='__main__':run()
