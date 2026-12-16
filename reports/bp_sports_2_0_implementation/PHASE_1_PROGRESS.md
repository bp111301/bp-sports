# Phase 1 progress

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
