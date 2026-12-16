# Phase 1 progress

**Current status (2026-12-16 UTC): owner-approved Phase1 rollout deployed and independently verified. Earlier no-merge/no-deploy statements below describe the pre-approval checkpoints and are superseded. Read PHASE_1_DEPLOYMENT_REPORT.md for final evidence and limitations. Phase2 not started.**

## Baseline and safeguards
- Worktree: `/workspace/bp-2-phase1`; branch: `implementation/bp-sports-2-phase1`.
- Base: `753ee335b2c59844e77514c47ced6feec1201140` (origin/main at start).
- Full authorized scope: PHASE_1_REQUEST.md beside this file.
- Prior audit: `/workspace/bp-2-audit/reports/bp_sports_2_0_audit/`; do not repeat the audit.
- Production deployment and merges are NOT authorized. No model training/promotion, edits to frozen artifacts, original saved forecasts or historical evaluation outputs.
- Existing cancelled draft in `/workspace/bp-cfb-elo` must remain untouched.

## Checkpoint 0 — setup
Completed: inspected worktrees and uncommitted changes, fetched current refs, isolated implementation branch, retained full request. Independent implementation is running in parallel.
Tests: none yet (setup only). Audit baseline: 271 main tests passed; this is a historical comparison, not current verification.
Commits: setup commit follows; obtain with `git log --oneline -5`.

## Ownership (shared worktree; root integrates and commits)
- input_safeguards: prediction_reliability.py; research/cfb input validation and producers/capture; targeted tests.
- historical_runtime: immutable research output runner/manifests, preservation verifier, workflows except matchup_previews.yml; companion NHL research branch if needed.
- semantic_corrections: pipeline/check_finals.py; research/cfb/settle_predictions.py; semantic persistence and correction modules/tests.
- preview_delivery: preview producer, loader, tests and matchup_previews workflow.
- coverage_revisions: new coverage/revision modules, builder and tests; no existing producer/UI edits.
- root: dashboard integration, preservation baseline, checkpoint testing/commits, final reports and PR preparation.

## Remaining checkpoints
1. Confidence/scope/identity safeguards; immutable research outputs.
2. Semantic persistence and verified correction overlays, identity review.
3. Bounded previews, coverage, durable revisions, workflow/runtime hardening.
4. Dashboard reliability, full regression, responsive local verification, preservation report, PRs.

## Known issues / blockers
- Prior audit found owner workflow permission and vulnerability settings APIs returned 403; verify within available access and document unresolved owner actions.
- Companion research branches contain producer code absent from main; changes must be reviewable separately where necessary.
- Local runtime differs from certain frozen producer runtimes; never load/rewrite artifacts with incompatible dependencies.

## Resume exactly
1. Read this file and PHASE_1_REQUEST.md. Inspect `git status --short`, `git log --oneline -8`, and active agent messages before edits.
2. Use `/tmp/bp-audit-venv/bin/python`; inspect tests and changed files. Run targeted tests first. Do not repeat data audit or backtests.
3. Integrate agent contracts into existing cards/details without altering raw probabilities or historical grade records.
4. Commit completed tested checkpoints using explicit file paths, updating this file with test commands/results and commit identifiers.
5. Finish eight requested reports, full regression and local 390/768/1440 checks. Open review PR(s); do not merge/deploy.

## Checkpoint 1 — safeguards implemented
- NHL presentation assessment preserves raw values and hides estimates with missing/invalid PP/features/identity/provenance or audited unreliable extremes; documented Seattle regression covered.
- CFB frozen non-bowl FBS scope is explicit. Upcoming unsupported bowls no longer count as missing supported inputs. Independent ordered IDs/names and archived identity evidence quarantine unresolved orientation changes without swaps.
- Read-only diagnostic: 774 regular inputs accepted, four postseason source rows excluded, Indiana–UCLA quarantined; all seven audited future bowls unsupported. No source Elo correction was guessed.
- Versioned research runner executes only explicitly requested research in disposable copies with source/data/model/output/runtime/date manifests. Historical outputs remain untouched. CFB legacy regeneration workflow changed to manual preservation verification; NHL companion branch being prepared separately.
- Modified files: prediction_reliability.py; research/cfb/input_validation.py and both live builders; CFB receipt collector/tests; pipeline/versioned_research.py, verify_preservation.py; CFB legacy research workflow; safeguards tests; baseline hash and historical-version reports.
- Test: `/tmp/bp-audit-venv/bin/python -m pytest -q tests/test_prediction_reliability.py tests/test_cfb_input_validation.py tests/test_versioned_research.py tests/test_cfb_research.py tests/test_cfb_settlement.py research/challengers_20261028/test_safety.py` — **45 passed**. Log `/tmp/bp-phase1-checkpoint1.log`.
- Baseline manifest: 233 existing model/data/historical result files, 111,017,895 bytes. Original files have not been intentionally modified.
- Blockers: feature ownership requires upstream evidence; local sklearn1.8 differs from frozen CFB build1.9.1 (no full inference/backtest used). Owner security API403 remains.
- Checkpoint commit follows; use git log for hash. Next: semantic state/corrections checkpoint2; remaining integration and tests continue in parallel. No production merge/deployment.

## Checkpoint 2 — semantic persistence and corrections
- Commit 1: `afc1e92f1`; setup: `8de5c0bd4`.
- Final checks/CFB settlement summaries and confidence research reports now compare durable state before writing. Poll timestamps/per-run counters are excluded only in explicitly scoped operational reports; immutable receipt timestamps remain intact.
- Tests execute 100 unchanged checks each for NFL, CFB and NBA in temporary Git repositories: zero resulting Git changes, one confirmed settlement, no duplicate grade. NHL and shadow settlement paths retain unchanged row bytes.
- Six NBA/CBB official score discrepancies reverified and recorded in a new append-only sidecar, with source hashes/time/review status. Original score observations, forecasts, and grades unchanged; no winner changes among these six.
- New bounded scheduled/manual reconciler handles future correction chains and requires manual review for winner changes. CBB 401920567 remains identity review; it cannot grade against the changed opponents.
- Modified files: pipeline semantic_state/result_corrections/reconcile_official_results/check_finals; CFB settlement, confidence collector; new correction workflow/sidecar; associated tests and evidence.
- Tests: final_checks + phase1_persistence + official_reconciliation + cfb_settlement — **44 passed**, log `/tmp/bp-phase1-checkpoint2.log`.
- NHL companion draft PR: https://github.com/bp111301/bp-sports/pull/38, commit `e6d844e55`; four companion tests and preservation check passed. Not merged.
- Remaining: preview/registry/revision/workflow integration checkpoint3; UI/full regression/preservation/PR checkpoint4. No deployment.

## Checkpoint 3 — delivery, coverage, lineage and workflow infrastructure
- Checkpoint 2 commit: `427e59219`.
- Bounded content-addressed preview index (2MiB) + per-game payload (256KiB), verified hashes/identities, lazy retrieval, explicit freshness/fallback metadata. Existing bundled archive retained byte-for-byte. Current 2,389-game archive experiment: 18,000,695B archive vs 460,127B index + maximum 9,140B selected game (97.4% less transfer).
- Official all-five-sport schedule/forecast reconciliation now creates derivative coverage and durable revision histories. Unknown scope/identity/input validation remains blocked; no missing historical picks backfilled. Reconstructed originals are labeled; observed revisions record first observation time and lock at earliest saved/official kickoff; live-state observations are rejected. Verified final result is a separate event.
- New hourly/manual registry workflow persists semantic changes and per-sport source failures. NHL estimates without input evidence remain under review. CBB eligibility uses independently matched producer schedule conference IDs; unresolved events remain explicit blocked entries.
- Read-only remote integration smoke used scratch outputs only. Sample as-of 2026-12-15T23Z: 14 CFB bowls unsupported; NFL16 available/14 blocked; NBA15 available/17 graded/42 awaiting; NHL20 blocked/54 awaiting; CBB346 available/36 graded/8 pending-grading/97 blocked. These are time-bounded diagnostics, not production state or final model performance.
- Future CFB receipt revisions carry validation status; archived reversed-input candidates cannot create new display revisions. Old unverified display revisions remain preserved but flagged in presentation.
- Reviewed workflow action refs pinned; frozen producer runtime requirements retained. Main score-archive writes use semantic comparison while live polling remains frequent. Owner APIs still403; watchdog overlap and shared-main writer races remain documented.
- Tests: previews + registry + scope UI adapter + game center + live scores — **50 passed**, `/tmp/bp-phase1-checkpoint3.log`. Registry-focused tests:20 passed. Full scratch main suite currently **334 passed**; final checkpoint repeat follows remaining tests/docs.
- Next: finish UI reliability projections, repeat final local browser sweep, exact preservation verification, complete reports and review PR. No merge or deployment.

## Checkpoint 4 — integrated verification and review preparation
- Checkpoint3 commit: `89e4951cc`.
- Shared compact/detailed NHL cards and analysis suppress unreliable percentages, including narrative fallback. CFB scope/input states appear on boards/details; unsupported schedule-only entries are visible through coverage. Corrected final scores are derived without changing original grades. Forecast history distinguishes retained/reconstructed/observed/current/closing records and explicitly says when history is unavailable.
- Kept sports navigation, tabs, team colors, cards, persistent analysis X control and owner controls. Added bounded coverage/health/history readers and source/fallback explanations.
- Local cold-start testing discovered retained imported UI code; bumped phase1 UI revision guard and reload chain. Final all15 sport×390/768/1440 views loaded the new history UI, persisted dialogs for6.5seconds, and closed withX. Zero observed browser/Streamlit exceptions, document horizontal overflow or tested clipped values. Season records passed at all3 widths. Additional NHL unreliable confidence/history-unavailable/bundled-analysis status checks passed. Evidence: evidence/local_ui/SUMMARY.json. Production unchanged.
- Final scratch main regression: **339 passed (23.30s)**. Confidence shadow/projection safeguards: **31 passed**. Final confidence fallback tests:11passed; registry/lock/display follow-up25passed. Final focused detail/display/UI tests passed after preserving the CFB review flag in detailed mode. Logs/results are in TEST_RESULTS.md and evidence/main_tests.txt/confidence_tests.txt.
- Exact SHA256 preservation: **233/233 protected files unchanged**,111,017,895 bytes. Publishing checker passes against initial base. `git diff --check` passes;42 external action refs immutable; registry retry shell syntax passes.
- Bounded correction workload reviewed against current and historical counts: previous300 cap was below observed431 seven-day peak; raised to1000 with explicit failure/no silent truncation and400-event regression.
- Eight requested final reports completed. Remaining issues are documented, including owner403 security settings, upstream identity/input evidence, runtime parity, watchdog overlap/main-writer races, remote-artifact/hosted rollout verification, and prospective history limits.
- No training, promotion, merge or deployment. Checkpoint4 commit and main review PR follow. Next session: read final review section below and review PRs; do not rerun audit/tests without new changes or evidence. Hosted verification requires explicit deployment approval.

## Review PRs and CI follow-up
- Main draft PR: https://github.com/bp111301/bp-sports/pull/39, branch `implementation/bp-sports-2-phase1`.
- Checkpoint4 code/report commit: `51c1bb3c2`.
- NHL companion draft PR: https://github.com/bp111301/bp-sports/pull/38. Initial protection commit `e6d844e55`; CI follow-up `e55838c3f` adds focused read-only PR validation. Its diff now includes the legacy generic NFL workflow (five files total); frozen/history files remain untouched.
- Creating review PRs independently exposed the audited cross-sport CI problem again: NHL PR38 invoked a legacy NFL producer and failed on its float/string settlement dtype. This irrelevant producer path is now excluded for PR events, with targeted NHL preservation tests instead. Main PR39 also now has a separate read-only 339-test validation job; forecast generation is restricted to non-PR events. Production schedules/dispatch behavior unchanged.
- Superseded main PR producer run49698941341 had already failed before a cancellation request could take effect; it was not cancelled. Its PR event could not commit forecast changes. The new read-only validation run replaces this producer path; old failed checks remain in GitHub history.
- Final focused UI tests after preserving detailed CFB review metadata:20passed. No new model/data writes.

## Resume after review
1. Read PR39 and PR38, this progress file, SUMMARY/TEST_RESULTS/REMAINING_ISSUES. Check latest PR head/check statuses before interpreting older runs.
2. All requested implementation checkpoints are complete; do not repeat audit/backtests. Review blockers and unresolved upstream identities. Do not begin Phase2.
3. No merge or deployment has been authorized. Await explicit approval, then follow ROLLBACK_PLAN.md rollout/verification sequence. New registry/partition paths can legitimately show unavailable in current production until rollout.
4. For additional edits, use this isolated worktree and targeted tests; repeat preservation and affected UI tests. Keep immutable data and event histories intact.

- CI follow-up code commit `4eac67fb9`. Companion PR38 read-only check passed (run49699165539). Main initial producer-path CI also exposed a new optional metadata NaN edge in mixed CFB frames; normalization/type checks and a regression were added. Nineteen affected UI tests passed; updated full local suite340passed. Original code is unchanged except this explicit typed-metadata fix; no forecasts were regenerated in the implementation checkout.

## Final refinement and review evidence
- Code commit `4722cbde7` fixed optional NaN metadata; GitHub read-only validation run49699565210 passed340tests (25.75s). Companion run49699165539 passed focused preservation checks; producer jobs skipped on PR events.
- Final refinement: current official QB review now blocks accepting an older apparently clean NFL revision; original saved data remains intact.21registry/history tests passed. The detailed NHL reliability subtitle now says confidence status; the CFB spotlight explicitly describes a raw saved estimate across saved games rather than the selected upcoming slate.20focused UI tests passed.
- Final full local suite: **341 passed (20.37s)**.31confidence research tests remain passed; no research code changed after that verification. Protected SHA256s233/233 unchanged.
- Additional detailed boards: **15/15** sport×390/768/1440 geometry checks passed, no exceptions/overflow/clipped status values/offscreen panels. Together with compact15views and records3views, all requested widths are covered. Evidence in DETAILED_SUMMARY.json; final subtitle/copy changes were focused-test checked and shorter than the tested labels.
- Final refinement commit follows this report; use `git log -1` or PR39 head for its exact SHA. All code is on the isolated review branch. The final PR head CI is checked after push. No merge, deploy, model training or challenger promotion.

## Final NHL missing-indicator regression
- Refinement commit `d04ee93e5` passed GitHub read-only validation (run49700200387;341tests locally at that point). No producer ran on its PR event.
- Added fail-closed handling for imputed power-play missing indicators and invalid optional provenance/reference bounds. This closes a presentation validation edge without changing a raw prediction.13targeted tests passed.
- **Final complete local main suite:343passed (20.52s)**; confidence research31passed, protected baseline233/233 unchanged. Full log updated in evidence/main_tests.txt. Final source commit follows; PR39's head and checks are the review source of truth. PR38 remains focused-CI green.
- No remaining implementation tasks outside documented blockers/limitations. No deployment or Phase2 training. Local Streamlit process is port8519; preview can be requested before any approved rollout.

## Controlled rollout authorized
- Owner explicitly approved the controlled rollout, NHL companion first, latest-head CI/preservation/regression gates, remote artifacts, hosted verification and workflow smoke tests. Phase2 remains unauthorized.
- Initial refs: main753ee335b; NHL55621a736. PR38 head e55838c3f targets nhl-v1-research; PR39 head5bd55f653 targets main. Published latest-head CI checks passed; producer jobs intentionally skipped on PR events.
- Required-check configuration inspection returns403 on both branches. All reported checks are green; normal merge API will enforce server-side protections. No admin bypass is authorized or used.
- Starting deployment evidence and production baseline capture. Continue automatically through verification; preserve legitimate new rows/results during any rollback.
- PR38 merged first into nhl-v1-research through the standard API with exact head guard. Merge commit:71d183cc92c0a6c29e12fbafa3fc896bdb4688a3. Companion local four-test suite and publishing preservation check passed immediately before merge.
- Refetched latest main753ee335b; implementation is already based on it (no concurrent production commits to reconcile at this checkpoint). Exact233file hashes and publishing preservation against origin/main pass. Final diff adds only six new correction observations under data/reliability; zero existing model/data/evaluation files changed. Workflow differences match reviewed safeguards, action pins, read-only PR validation and new derivative registry/corrections jobs.
- Controlled NHL protection smoke workflow49702103256 succeeded on merged71d183cc, read-only preservation job only.
- Premerge review found and repaired the separate confidence collector's remaining postseason scope gate. It now shares frozen scope/identity classification; unsupported bowls do not fail, while genuine regular-season gaps still fail after preserving valid captures/settlements. Targeted new regressions cover seven audited bowls and missing supported inputs. This repair is revalidated on PR39 before merge.
- Explicit remote refspecs are used for all six branches during preservation verification (the checkout's default fetch mapping covers main only).

## Production rollout — merged and corrective verification
- PR39 merged6807dec036e6af30eb86acaac333c97e381c5068 after latest a739ebe3c CI49702323010 passed and343local tests+41targeted confidence/scope tests passed. No model/evaluation or existing forecast files changed in the merge.
- All five producer workflows succeeded; five-sport final grading workflow49702654388 succeeded. Initial push grading run was cancelled by existing concurrency/queued writers; no data was discarded. NHL protection smoke49702103256 passed.
- Preview workflow49702532943 published2,392contexts: remoteindex460,703bytes, largestpayload9,140bytes. Every published file hash/size verified locally; remote index and a payload from each sport independently fetched and verified. Artifact commit5e9a89858.
- Existing hosted app rebooted through authenticated Streamlit controls; repository/branch/main file independently confirmed asbp111301/bp-sports/main/app.py. Coverage/history UI visible and app healthy. Accessible owner UI cannot expose deployed commit/logs; adding read-only runtime source fingerprint instead of inferring a revision.
- Production smoke revealed a corrections test-fixture dependency bug: global offline-score fixture imported pandas in the intentionally lean correction job. Fix keeps all correction assertions running and omits only unrelated fixture setup when pandas is absent;12tests pass in clean requests+pytest environment without pandas.
- Healthy empty CFB current slate exposed an incorrect Detailed-view unavailable error hiding saved history. Fix uses preserved ledger and an explicit no-supported-current-forecasts message; existing affected UI regression passes. No predictions are invented for bowls.
- Confidence bowl errors are gone (21unsupported,0coverageerrors). Known historical401869534 identity mismatch kept grading rejected and made shadow run49702532928 fail. Exact independently verified incident quarantine now records saved eventSHA/canonical official fingerprint/source evidence; remains unresolved/excluded and visible, never swapped/graded. Changed fingerprints and new conflicts remain fatal. Original grader unchanged.48targeted safeguard tests pass; production forecast replay confirms original rejection and zero settlement created.
- Current cumulative preservation:325frozen artifacts unchanged,25ledger paths preserve originals; legitimate new forecast appends include16NFL,12NHLcandidate rows,47CBB and existing challenger captures. No rollback required for data integrity. Post-rollout comparison is refreshed after all smokes.
- Corrective branch deployment/phase1-verification prepares a reviewed PR with runtime provenance, lean fixture, exact quarantine and empty-slate UI repair.344main tests+42confidence/projection tests passed; focused UI25passed; fingerprint6passed. No Phase2 development.
- Corrective PR40 merged f83afc735f47e9bd14afb2d4de8514ee532ac99f after CI49704610516 passed. Subsequent production confidence49704922980 and score refresh49704923219 pass. Known historical identity remains unresolved/excluded with explicit warnings; new conflicts still fail. Earlier score refresh failure was the empty-CFB-board bug now repaired.
- Extended live validation found repeated NFL ledger captures incorrectly classified as ambiguous and a producer/grader metric difference of1e-16 creating a report-only commit. Final repairs normalize only consistent same-game/model/identity snapshots, retain the earliest original, preserve verified current revisions, deduplicate reconstructed copies of retained originals, and reject conflicting same-capture probabilities. Aggregate summary comparison tolerates calculator noise only for brier/log_loss/accuracy; raw forecast/source/count comparisons remain exact and stored values are never rounded.
- Corrections job was queued/cancelled under the shared NFL writer group. It now has its own serialized queue and bounded push retries for its separate append-only sidecar; existing polling schedules unchanged. Documentation-only pushes no longer invoke the NFL producer; scheduled/manual/code refreshes unchanged.
- Final candidate358main tests pass,42confidence/projection tests remain passed;64focused backend tests pass. Read-only real NFL replay normalized3101rawrows into159canonicalgames, reconciled16futuregames with zero blocked reasons, without modifying source rows.
- Final source fingerprint candidate:30b76d9c582b9675fe5a85683a201db51a7f7dcaeb7264c8f85a227b04100bde. Final hosted comparison follows reviewed merge. Production data continues to evolve legitimately; preserve new captures/settlements during all updates and any rollback.
- PR41 merged7eac079578ab6a645567264bae0ecbd9cba61682 after latest-head CI49705885578 passed358tests. Production corrected registry49706237211, corrections49706232270, scores49706221158, NFL49706221139 and five-sport grading49706395723 all pass. A later preview refresh49707111740 also passed.
- Hosted source fingerprint independently matched at390/768/1440; observed Python3.14.11/Streamlit1.66.1/pandas3.1.2. All six official corrected score pairs and labels verified in actual cards. Final frozen artifact/ledger comparison passes.
- Full hosted geometry sweep found one real remaining issue: Detailed CFB unsupported confidence label exceeded its326px phone panel by14px. A scoped reliability-status class reduces/wraps only textual statuses; ordinary numeric probabilities and team colors remain unchanged. A later mobile .prob nowrap rule was explicitly overridden; local390px CFB panel now scrollWidth==clientWidth326. This repair is reviewed in a final small UI PR before declaring no clipping.

## Final controlled rollout checkpoint — verified
- PR42 merged4751285aea986aa8805dc4fcb59aedb42ccf74d4 after CI49708528573 passed358tests. Final hosted CFB/NHL390px textual confidence panels measured without clipping; no exceptions. All-three-width final runtime fingerprint matches `a1a5f72b1f74b11eeda1e8a222a347986c095b320b024d0f0dbdb608cd5faa53` and checkout4751285.
- Latest production NFL49708786418 and scores49708786664 passed on4751285. Five-sport checking49708229809 passed. Final evidence preserves initial failures and their remedies; no checks bypassed.
- Final preservation snapshot03:18:44UTC:325frozen artifact entries unchanged,25ledger paths preserved, four append-only receipt prefixes intact, zero errors across six explicitly fetched branches. Legitimate new rows retained.
- Remote preview index2399games validated, all local published hashes and five remote sport samples pass. Six official correction scorecards verified publicly. Lineage hashes/unique captures/kickoff locks pass, including16NFL games with original plus new observed captures.
- Final report: PHASE_1_DEPLOYMENT_REPORT.md. Browser sweep30views plus targeted rechecks recorded under deployment_evidence/live_ui. Initial clipping and two harness timing limitations remain recorded alongside successful final rechecks.
- Owner403settings/security, unresolved identity/feature reviews, runtime mismatch and unobserved long-term notification delivery remain explicit. No guessed grading, frozen model edit, historical rewrite or Phase2 development.
- Resume: review final report; preserve evolving legitimate data in any rollback. Do not repeat full audit/backtests or start Phase2 without separate authorization. Report/evidence publication is the remaining administrative step.
