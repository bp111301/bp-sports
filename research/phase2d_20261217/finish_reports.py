"""Final Phase2D review documents from measured, saved evidence; no acquisition/model calls."""
from pathlib import Path
import hashlib,json,re,shutil
ROOT=Path(__file__).resolve().parents[2];P=ROOT/'reports/bp_sports_2_0_phase2d';E=P/'evidence'
def load(n):return json.loads((E/n).read_text())
def md(name,text):
 with (P/(name+'.md')).open('x') as f:f.write(text.strip()+'\n')
def save(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('x') as f:json.dump(value,f,indent=2,allow_nan=False);f.write('\n')
def run():
 nhl=load('nhl/readiness_v3.json');src=load('sources/final_validation_v2.json');op=load('nhl/operational_smoke_v3.json');resources=load('operations/resource_reconciliation_v3.json');pres=load('preservation/closing_v1.json')
 assert nhl['technical_gate_B_recommendation'] is False and src['observation_count']==406 and pres['passed']
 table='| Sport | Operationally exercised collectors | New semantic observations | Verified availability | Outstanding limits | Candidate / shadow readiness | Next action |\n|---|---|---:|---|---|---|---|\n'
 entries=[('NHL','Official schedule/PBP, completed team/goalie facts',41,'25 payloads; 10 required PBP games; archived/current parity','One target; full-scope coverage, continuous freshness, private retention and rights unverified','Original validator blocked; compatibility version locally works; Gate B incomplete','Approve scoped data preparation only after storage/rights review'),('NBA','Provider injury statuses; official PDF receipts',114,'112 exact provider statuses plus two documents','No official-player crosswalk or game-roster proof; automatic index blocked; no observed transition','Existing models retained; failed new candidates inactive','Collect permitted timed statuses; keep unknown statuses unknown'),('NFL','Official injury/practice tables',278,'8 QB and 41 OL rows; exact official player paths','268 game statuses unknown; GSIS/PFR crosswalk absent; weather403','Frozen V4 retained; no new shadow candidate','Resolve source identity and forecast access without tuning old failures'),('CFB','Current affiliation/aggregate team statistics',2,'Selected-team sample; empty current slate explicit','No verified QB/opt-out/coaching availability; no postseason model support','Frozen V1 retained; bowls remain unsupported','Collect verified future evidence; retain quarantine'),('CBB','Events/venues, current affiliation/statistics',12,'Ten event identities plus two selected-team facts','Provider venues are not verified true neutral; no game roster','Existing frozen model/challenger retained; no new shadow','Build dated venue/affiliation/roster evidence')]
 for s,c,n,a,l,g,next_action in entries:table+=f'| {s} | {c} | {n} | {a} | {l} | {g} | {next_action} |\n'
 overview=[dict(zip(['sport','collectors','new_semantic_observations','verified_availability','limitations','candidate_shadow_status','next_action'],r)) for r in entries]
 save(E/'consolidated_v1/collector_overview.json',{'new_semantic_observations':447,'rows':overview,'publication_clocks_known':0,'live_injury_transitions_observed':0,'qualifying_predictions':0,'unattended_collection_active':False,'shadow_active':False})
 md('EXECUTIVE_SUMMARY','# Phase 2D implementation findings\n\nThe implementation portion is complete: current-source acquisition, NHL parity/local inference, immutable observations, an isolated registry, correction-aware monitoring and inactive evaluation/activation configurations are implemented and tested. **Nothing was scheduled, promoted, merged or deployed; Phase 3 did not begin.** Owner-only storage/rights/activation decisions and future independent evidence remain separate.\n\n'+table+'''\nOperationally exercised means bounded current-source acquisition/parsing/storage/replay. It does not establish continuous operation or independently verified game availability. The447 observations are semantic records, not447 games; NHL raw payload/game/shot counts are reported separately. Publication clocks remain unknown and no live injury/goalie transition is claimed.

## NHL result and exact remaining gate

The strict original Phase2C research validator rejected current official Utah ID68 versus historical59. That failure is preserved. A separately versioned adapter pins32 authoritative current IDs without aliasing or transferring history; weights, feature formulas/order and normalization remain unchanged. Archived591-game/48,372-attempt parity and saved probability replay pass. Ten current required prior games provide831 eligible attempts, with no required missingness in that bounded sample.

A genuine future STL-at-BOS operational smoke generated actual2026-12-17T18:47:03Z before the23:00Z cutoff: raw Boston probability65.525%, research control62.525%. No failed Platt calibration, target-game outcomes or actual starter was used. The smoke is excluded from qualification/public totals. Candidate-plus-control inference took1.229ms locally; this is not hosted latency.

Gate B remains incomplete for the compatibility envelope: only one target was exercised, so >=95% scope coverage/outage behavior is unestablished; continuous freshness/recovery, approved durable private retention, rights/scope/alerting and version/protocol review remain open. Neither prior prospective superiority nor confirmed goalie information is required for this shot-quality candidate. Raw bounded sanity checks pass; prospective calibration remains an evaluation objective. The original v4 remains blocked on the current identity boundary.

## Completed infrastructure and validation

ObservationArchive reuses the Phase2B contract, adds process locks and immutable poll receipts, and preserves semantic first-seen clocks.100 unchanged polls produce no semantic events or database changes. Eight simultaneous first writers produce one state with eight receipts. Interrupted per-record batches replay safely. The registry enforces immutable originals, append-only revisions/schedules/blocks, lock-time cutoffs, exact model identities, final-only grades and official correction provenance. All cohorts remain inactive. A read-only binding resolver verifies actual local source content/receipt/clock consistency; it does not certify provider rights or game availability.

Monitoring exposes daily/weekly/rolling7/30/cumulative JSON/CSV, initial/closing forecasts, paired controls, coverage and corrections. Matching requires the same ordered game/cutoff and creation within300seconds. Fixture outcomes are clearly synthetic. Poll freshness is separately derived from receipts; a failed poll does not refresh success or rewrite an observation's first-seen clock.

619 main regression tests and46 legacy checks passed. Fresh six-branch preservation protects325 artifact entries,25 ledgers and all3,724 inherited files, including195 Phase2A entries,216 Phase2B additions and200 Phase2C additions. Legitimate production appends remain intact. No hosted deployment/continuous collection was verified.

## Resources and next decisions

A reconciled selected-scope scenario estimates125requests/day,1.19GB/month transferred, roughly0.24–2.37GB/month physical raw storage plus receipts/database/backups, and540–1,620 monthly runner wall minutes under explicit latency assumptions. This is not a billed quote; account quotas, rounding, storage charges and actual cadence remain unverified. No paid service was purchased. Current HTTP/archive duplicate copies are included in the storage bound.

No installed collection workflow is ready for unattended activation yet. Disabled review configuration sits outside .github/workflows without triggers/jobs/entrypoint. Technical manual collectors can support a limited separately approved rollout after private durable storage/restore, scope and source-policy review. See OWNER_APPROVAL_CHECKLIST for separate A collection, B eligible NHL shadow, C future promotion and D Phase3 decisions. Phase3 can be approved independently using the read-only interfaces while future model evaluation continues.
''')
 md('CANDIDATE_QUALIFICATION','''# Candidate qualification

| Candidate | Gate A research | Gate B shadow | Gate C promotion |
|---|---|---|---|
| Original Phase2C v4 shot quality | Retained unchanged | Blocked: historical validator rejects currentID68 | No independent qualification |
| Current-ID compatibility + source-guard envelope | Separately versioned technical continuation; same weights | Not recommended yet: full-scope coverage, continuous reliability, private storage/rights and reviewed protocol/activation missing | Not evaluated; no independent cohort |
| NBA player/rotation variants | Failures preserved | No stable Phase2C added value; no activation | No |
| NFL QB/line variants | Failures preserved; V4 retained | No new candidate; no retuning | No |
| CFB research hypotheses | Retained without new fitting | No new activation; bowls unsupported | No |
| CBB unselected four factors | Exploratory only; not preselected winner | No new activation; existing challengers retained | No |

Authoritative NHL decision is evidence/nhl/readiness_v3.json; earlier summary_v2 is preliminary. The candidate-specific blockers are operational and source-contract requirements, not a demand for prospective superiority before shadow testing. Current witnessed clocks are usable from observation onward despite unknown historical publication. This candidate has no target-goalie feature, so missing confirmations are not its gate.

Locked compatibility identity is adapter_manifest_v1.json plus original shot/game/control hashes and explicit source guard. Evidence/evaluation/protocol_v2.json locks the inactive compatibility-aware review draft. The current adapter supports2026–27; the planned3,628-game qualification target exceeds one season. Before activation, review an additional-season compatibility/cohort policy rather than silently rolling versions or pooling changed models. Evaluation start remains null.

No owner approval, scheduled collector, prospective writer or promotion occurred. Low-level registry references receive structural validation; the optional trusted binding wrapper verifies actual archive content and clocks, while model-specific semantics and source rights still require review.
''')
 md('OWNER_APPROVAL_CHECKLIST','''# Separate owner decisions — none granted here

## A. Research data collection activation

Review the exact collectors and selected teams/venues in SOURCE_COLLECTOR_REGISTRY and the inactive operations configuration. Approve permitted ongoing usage, private durable storage/retention, restore/hash verification, actual quotas/cost ceiling, source windows/rate limits, freshness and bounded alerting. Begin with a declared limited scope, potentially NHL completed games plus selected verified status feeds. No restricted raw bodies in public Git/artifacts. No model forecasts or public totals are authorized by collection approval.

Status: manual adapters verified; no installed runnable workflow. Durable private backend/restore and source-policy/scope decisions are blockers. Activation requires a separately reviewed pinned workflow, not copying this disabled document into .github/workflows. No approval is being assumed.

## B. NHL shadow candidate activation — only after Gate B

Do not activate the original strict v4. Review the separately versioned current-ID/source-guard envelope and frozen raw weights. First establish full declared-scope coverage/outage behavior and continuous freshness/recovery, resolve storage/rights, and lock compatibility-aware protocol/start/date/cohort/controls. Confirm trusted source-reference binding, validated missingness blocks, immutable revisions/final grading and isolated writer mode. The low-level registry deliberately provides only fixture/operational-testing modes today; an approved prospective writer remains a separately reviewed activation integration.

Status: Gate B incomplete; no recommendation to switch on now. One operational test is not an approved cohort. No prior prospective superiority requirement is imposed.

## C. Future production promotion

Requires independent prospective evidence, sufficient matched samples, acceptable accuracy/proper scores/calibration/coverage, reliability, preservation, rollback and explicit promotion approval. Future source collection or shadow approval grants none of this. No promotion proposed inPhase2D.

## D. Phase 3 development

Can be approved independently of future games and qualification. Use the read-only schema/handoff to improve dashboard and notifications while preserving production model/prediction behavior. Keep fixtures, operational tests and research outputs outside public accuracy totals. Approve its scope separately; no public redesign or notification sending began here.
''')
 md('REMAINING_LIMITATIONS','''# Remaining limitations and unverifiable claims

No continuous collector, hosted shadow, production deployment or independent prospective evaluation was activated. Manual current-source samples cannot establish all-season coverage, future reliability, notification rates or a freshness SLO. The current cloud workspace is not an approved unattended durable archive. No hosted restore/rollback was tested.

NHL archived parity and one current target pass for the separately versioned identity adapter. Original v4 rejectsID68; no68-to59alias was made. Full-scope>=95% coverage and critical outage blocking rates are unknown. Missing critical inputs block rather than use unvalidated imputation. Current finite probabilities and within-training-range inputs do not prove calibration/superiority. The failed historical Platt transform remains unused. Confirmed goalies are not required for this candidate, but goalie-announcement collectors remain unavailable for goalie-aware research.

The compatibility-aware protocol is inactive and scoped to the current serving envelope. Its3,628-game proposed minimum cannot be completed in one NHL season; future-season compatibility/cohort rules require preactivation review. Development variance/power assumptions are uncertain and not a joint guarantee of all safety endpoints. No favorable interim stopping or retuning is authorized.

All447 newly captured semantic observations have unknown publication clocks. Current first-seen clocks prove availability only from actual observation. No live injury transition was observed. Exact provider IDs do not establish cross-provider mappings or announced game availability. NBA official PDF names lack reliable canonical player mapping; automatic current-index discovery remains blocked. NFL268 game statuses remain unknown, with GSIS/PFR crosswalk unresolved and NWS403 respected. College affiliation/statistics are selected-team current facts, not roster/QB/opt-out/true-neutral histories. Bowls and historical quarantines remain unchanged.

Local capture/registry integrity verifies receipts, hashes, timestamps and append-only behavior; it does not authenticate every remote claim or grant source rights. Fixture grading/reporting validates code behavior, not real model performance. Source-level latest-poll freshness is distinct from semantic first-seen and individual feature freshness. Per-record observation batches are replayable but not all-or-nothing transactions. Local locks do not replace distributed private-storage checkpoint concurrency.

Provider quotas/commercial/redistribution rights, durable storage credentials/retention, team scope, runner billing/quota and alerting remain review items. Budget figures are explicitly scoped scenarios, not full-league coverage or hosted invoices. The configuration is deliberately nonrunnable outside workflows; owner approval alone is not evidence that rollout prerequisites have passed. No paid resource was purchased.

Frozen models, public app/deployment logic, historical records and all inherited research files remain unchanged. Hosted production behavior was not independently reverified in this research implementation assignment.
''')
 # Compact actual regression logs and source/test attestation.
 (E/'tests').mkdir(exist_ok=False)
 for srcpath,name in [('/workspace/phase2d-main-tests.log','main.txt'),('/workspace/phase2d-legacy-tests.log','legacy.txt')]:shutil.copyfile(srcpath,E/'tests'/name)
 main=(E/'tests/main.txt').read_text();legacy=(E/'tests/legacy.txt').read_text();assert '619 passed' in main and '46 passed' in legacy
 setup=load('preservation/regression_setup_v1.json');checks=[]
 for section in ['source_file_hashes','test_file_hashes']:
  for rel,h in setup.get(section,{}).items():checks.append({'path':rel,'tested_sha256':h,'current_sha256':hashlib.sha256((ROOT/rel).read_bytes()).hexdigest(),'match':hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==h})
 assert all(c['match'] for c in checks),[c['path'] for c in checks if not c['match']]
 save(E/'tests/final_results_v1.json',{'main_passed':619,'main_seconds':45.70,'warnings':9,'legacy_passed':46,'legacy_seconds':8.32,'baseline_main':535,'new_guards':84,'checks':checks,'all_copied_sources_tests_match':True,'new_report_helpers':'Compiled and exercised separately; no prediction/capture/registry/model behavior changes after suite.'})
 md('TEST_RESULTS','''# Tests and verification classes

**619 main tests passed**, nine inherited pandas warnings,45.70seconds. **46 legacy research tests passed**,8.32seconds. The535-test inherited baseline plus84newguards pass. New tests: NHL16, source8, observation13, registry17, monitoring19, evaluation5, binding4, freshness2. No check was bypassed.

Tests ran in isolated scratch `/workspace/phase2d-regression-20261217-v1`. Frozen NFL bundle fragments were decoded and unchanged legacy fixtures restored only there; no historical prediction/evaluation was regenerated. Every source/test hash captured at scratch creation matches the final tested implementation. Report/archive helpers written later are administrative and separately compiled/exercised. Exact logs and attestation are under evidence/tests; setup and commands under evidence/preservation/regression_setup_v1.json.

Verification classes remain distinct:

- Deterministic fixtures: concurrency,100unchangedpolls, time/schema/identity guards, registry cutoffs/revisions/final grading/corrections, coverage/paired reporting and recovery.
- Archived replay:591NHLgames/48,372attempts; ordered feature arithmetic/weights/probabilities within1e-12; no retraining.
- Actual current sources:25NHLpayloads plus406other-sport observations;41NHLsemanticfacts; raw hashes/receipts verified. Zero real live status transitions claimed.
- Local operational inference: one future matchup, two retained actual smoke runs; canonical18:47:03UTC pre-cutoff source-bound raw candidate/control inference. Excluded from qualification.
- Hosted deployment/continuous collection/independent outcomes: not performed and not claimed.

Fresh six-production-branch closing preservation passed at2026-12-17T18:50:24.528903UTC:325protectedentries,25ledgerpaths,all3,724inheritedfiles,195Phase2A entries,216Phase2B additions,200Phase2C additions. Existing legitimate appends remain intact. Prior candidate/catalog/input validation checked1,221references across934files. Final packaging integrity is recorded separately.

The review PR is stacked on the Phase2C research branch. Main-only automatic CI may list no checks; local passes must not be represented as GitHub CI execution. No production merge or workflow dispatch occurred.
''')
 md('REPRODUCE','''# Reproduce Phase 2D

Branch `research/bp-sports-2-phase2d` inherits Phase2C `45258e61c4a172b9118dab2e58504fb17fa087f9`; preparation commit `006ad60e1`. Later full source/package/PR references are in PHASE_2D_PROGRESS and evidence/code_reference.json. Preserve every inherited file and failed result.

Use isolated Python3.12 and research/phase2d_20261217/requirements-research.txt, plus sources/requirements-sources.txt for beautifulsoup4. Actual scientific runtime is `/tmp/bp-audit-venv/bin/python`; default shell Python lacks pyarrow metadata. PDF sampling requires the recorded pdftotext executable. Use one OpenBLAS/OMP/MKL thread. No production dependencies changed.

Raw data and local stores are under `/workspace/bp-phase2d-data`, with inherited research data under `/workspace/bp-phase2b-data` and `/workspace/bp-phase2c-data`. Their manifests and hashes are authoritative; the ZIP contains compact evidence/code, not restricted raw bodies or all local datasets. Missing bulk files/rights are real replay blockers, not permission to fabricate or fetch restricted data. Read-only preservation verifies inherited candidate/catalog/input hashes before work.

NHL: follow evidence/nhl/VERSION_INDEX.md. Canonical readiness is readiness_v3.json, operational_smoke_v3.json, adapter_manifest_v1.json, source_binding_audit_v1.json and archived_parity_v2.json. `nhl_finalize.py` performs cached archived/current/source-bound audit without training or network. Choose a new version/output path rather than overwrite prior evidence. Current IDs are distinct by season; never alias68to59. Raw early probes remain locally retained with hashes, while Git-facing probe metadata is compact. Same-day/target outcomes and actual starters never enter pregame features.

Sources: `python -m research.phase2d_20261217.sources.poll --help` exposes one bounded manual request only. Source modes include NBA injury status, explicit official PDF, official NFL practice reports and selected college events/team/statistics. Confirm reviewed source policy/rights and exact team IDs before any new poll. Respect401/403/429 and body caps. Do not use a directory as game availability or a report label as publication. No scheduled workflow is installed.

ObservationArchive wraps inherited contracts with process locking, immutable poll receipts and per-record replayable persistence. Registry supports only fixture/operational-testing modes and never public paths. `binding.resolve_observations` checks actual local raw/semantic/receipt clocks and explicit expected source/entity/feature/event requirements; it is not remote truth or model-semantic certification. `record_prediction_from_archive` provides a guarded fixture/operational integration. No approved prospective writer mode is activated.

Monitoring: `build_report(snapshot,cohort_id,as_of,control_cohort_id=...)` is read-only; saved fixtures under evidence/monitoring/v2 are synthetic. Use `freshness_snapshot(archive_root,as_of)` for latest successful source polling, not semantic first-seen age. Exact game/cutoff and <=300second creation difference are required for paired controls. Do not mix fixtures, operational tests or research metrics into public totals.

Evaluation: protocol_v1.json preserves the original candidate draft; protocol_v2.json is the authoritative inactive compatibility-aware draft. Both have null starts/no approval. Validate all weights/adapter/source hashes. No future outcomes or independent cohort exists.

Regression: run `preservation prepare-regression --scratch NEW_PATH --output NEW_SETUP_JSON`; execute the two exact returned commands from scratch with the scientific Python. Frozen bundle/legacy fixtures are restored only there. Closing preservation requires a fresh explicit fetch of the six production refs, then `preservation closing --output NEW_JSON`. Existing evidence paths refuse overwrite.

Review operations/collection.disabled.yml and event-aware JSON outside workflows. The file has no trigger/jobs/entrypoint. Do not move/enable it, activate shadow predictions, merge production, purchase resources or begin Phase3without the corresponding separate approval. Recovery preserves all later legitimate records; never restore an old database over a newer ledger. The archive catalog and CONTENTS_SHA256 validate the review packet, not continuous hosting or future performance.
''')
 print(json.dumps({'reports_written':6,'new_semantic_observations':447,'main_passed':619,'legacy_passed':46,'source_test_hashes_match':True,'qualification_predictions':0},indent=2))
if __name__=='__main__':run()
