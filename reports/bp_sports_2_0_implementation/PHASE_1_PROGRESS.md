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
