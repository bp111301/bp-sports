# B.P. Sports 2.0 — Phase 1: Stabilization and Infrastructure

We are officially beginning implementation of B.P. Sports 2.0 following the comprehensive December 14, 2026 audit.

Repository: `bp111301/bp-sports`

The audit has been completed. Do not spend unnecessary time repeating the entire audit. Review the existing reports, particularly `REFINEMENT_ROADMAP.md`, and verify the current repository state before implementing fixes.

Act as a senior software engineer, machine learning engineer, data engineer, and quality assurance engineer.

## 1. Non-negotiable safeguards

- Preserve all frozen model weights, specifications, and bundles.
- Preserve all historical forecasts and original evaluation results.
- Do not retroactively generate missing forecasts and classify them as prospective predictions.
- Do not introduce data leakage.
- Do not promote challenger models.
- Do not artificially increase prediction accuracy or confidence.
- Preserve existing working functionality across all five sports.
- Do not remove working features without approval.
- Do not expose credentials or secrets.
- Do not perform destructive Git operations.
- Use isolated development branches and reviewable pull requests.
- Do not merge into production or deploy without my approval.

Create a new development branch for Phase 1 after checking for existing branches and uncommitted changes.

## 2. Usage efficiency and continuity

We are operating under Codex usage limits, so work efficiently.

- Avoid repeatedly reading large datasets or unchanged files.
- Run targeted tests during implementation and the full regression suite at appropriate milestones.
- Avoid unnecessary full model backtests during this phase.
- Complete independent tasks in parallel where practical.
- Continue automatically from one task to the next.
- Do not stop after each completed task to ask for approval.
- If one task is blocked, document the blocker and continue with independent tasks.

Create a persistent progress file:

`reports/bp_sports_2_0_implementation/PHASE_1_PROGRESS.md`

Update this file after each meaningful checkpoint with:

- Completed tasks
- Modified files
- Test results
- Commit references
- Remaining tasks
- Known issues
- Blockers
- Exact instructions for resuming

If a session ends or usage runs out, the next Codex session must be able to continue from this file without repeating completed work.

## 3. P0 — Fix NHL confidence integrity

The audit identified a serious NHL probability reliability issue.

Audit baseline:

- Accuracy: 58.76%
- Brier score: 0.2729
- Log loss: 0.9404
- Predictions rated 90%+ confidence: 41 wins, 38 losses
- Mean confidence in that bucket: 99.22%
- Actual win rate: 51.90%

Investigate the existing Seattle missing-power-play-feature incident and associated feature processing.

Implement safeguards for:

- Missing or invalid model inputs
- Missing power-play statistics
- Invalid team identities
- Unexpected feature distributions
- Unreliable extreme probabilities
- Missing source information

Clearly flag compromised predictions in the dashboard.

When a probability cannot be trusted, show an appropriate state such as:

- Confidence unavailable
- Limited data
- Input validation failed
- Prediction under review

Do not simply cap percentages, replace them with invented values, or alter frozen model weights.

Preserve original raw predictions and distinguish them from presentation-layer reliability states.

Acceptance criteria:

- Known defective input fixtures trigger appropriate warnings.
- Compromised estimates are not presented as trustworthy confidence percentages.
- Existing frozen predictions remain unchanged.
- Regression tests cover documented missing-data incidents.

A new NHL challenger will be developed separately in Phase 2.

## 4. P0 — Resolve CFB bowl game coverage

The audit identified seven upcoming bowl games causing repeated missing-input failures because the frozen CFB V1 model excludes postseason games while the health gate treats them as supported.

Implement an explicit coverage classification system:

- Supported
- Unsupported by current model
- Temporarily blocked
- Awaiting required data
- Prediction available

Review all current bowl games against the frozen model specification.

Unsupported postseason games should remain visible where appropriate, with an honest explanation rather than an invented prediction.

Ensure:

- Unsupported games do not repeatedly trigger false operational failures.
- Genuine supported-game failures continue triggering alerts.
- No historical predictions are created retroactively.
- Frozen CFB V1 scope remains unchanged.

A dedicated postseason model can be researched later.

## 5. P0 — Team identity and input validation

Investigate the documented Indiana–UCLA-type feature orientation issue and all related team identity risks.

Implement or strengthen:

- Canonical team identifiers
- Provider-to-model team mappings
- Home and away orientation validation
- Neutral-site handling
- Opponent identity validation
- Event identity validation
- Source provenance

Do not guess or silently swap unresolved identities.

If an identity cannot be validated, quarantine the affected prediction or feature family and provide a clear reason.

Acceptance criteria:

- Reversed team identity fixtures fail safely.
- Unknown or conflicting identities produce actionable warnings.
- Corrected inputs include verifiable provenance.
- Frozen historical forecast rows remain unchanged.

## 6. P0 — Protect historical research and model outputs

The audit identified historical NHL research files rewritten by automated commit:

`6f60eb600a5709c5cf6ef0f8afb8056ee52a6ffc`

Eleven historical research-output files were affected.

Implement safeguards preventing future research jobs from overwriting previously published evaluations.

Include:

- Versioned research output directories
- Dataset manifests
- Model version identifiers
- Training and evaluation date ranges
- Source data hashes
- Runtime and dependency manifests
- Immutable historical result checks

Investigate workflow triggers that allowed research outputs to be regenerated.

Ensure future research runs create new versioned outputs rather than replacing previous results.

Do not silently restore, remove, or overwrite existing historical research files. Document discrepancies and preserve both versions where recoverable.

Acceptance criterion: rerunning a research job leaves previously published evaluation hashes unchanged.

## 7. P1 — Eliminate unnecessary GitHub commit churn

The December 14 audit identified:

- 280 NFL/CFB grading commits
- 272 timestamp-only changes
- Only four prediction-ledger changes

Investigate all grading, polling, score refresh, and health-monitoring workflows.

Implement semantic state comparison before persistence.

Separate polling activity from meaningful persistent changes.

Maintain frequent score and game-status polling, but create commits only when meaningful durable information changes, including:

- New forecasts
- Accepted pregame revisions
- Confirmed final results
- Grading changes
- Official corrections
- Meaningful health-state transitions
- Newly detected operational incidents

Do not create commits solely because a check timestamp changed.

Keep appropriate heartbeat and freshness information available without generating unnecessary repository writes.

Also investigate:

- Workflow concurrency
- Race conditions
- Duplicate scheduled jobs
- Unnecessary repository checkouts
- Excessive file rewrites
- API rate limits
- Redundant processing

Acceptance criteria:

- Replaying 100 unchanged successful checks creates zero Git commits.
- A new confirmed result creates exactly one meaningful state event.
- Duplicate workflow execution does not duplicate grading.
- Polling and dashboard freshness are maintained.

## 8. P1 — Reconcile incorrect scores and changed opponents

The audit verified:

- One outdated NBA final score
- Five outdated CBB final score pairs
- CBB event `401920567` has different opponents than its saved forecast

Reverify these findings against authoritative event sources and the latest repository state.

Implement a versioned correction mechanism that preserves original observations.

Corrections should include:

- Event identifier
- Original value
- Corrected value
- Source
- Reason
- Verification timestamp
- Review status
- Correction identifier

Display corrected scores in a derived view without erasing the original audit trail.

Keep event `401920567` under review until its identity has been independently resolved.

Do not automatically grade a game against different opponents.

Ensure correction events do not double-count wins, losses, or completed games.

## 9. P1 — Fix matchup previews and storyline delivery

The audit found:

- `data/matchup_previews.json` size: 16,934,850 bytes
- Remote loader limit: 16,777,216 bytes
- Silent fallback to bundled data

This causes potentially stale matchup analysis.

Replace the oversized monolithic delivery mechanism with an appropriate bounded architecture.

Evaluate:

- Per-sport partitioning
- Per-date partitioning
- Per-game context files
- Indexed retrieval
- Compression
- Cache invalidation
- Lazy loading

Choose the simplest reliable architecture that fits the current platform.

Preserve existing matchup previews and game analysis functionality.

Expose:

- Source freshness
- Last successful refresh
- Whether cached or bundled data is being used
- Data-unavailable states

Acceptance criteria:

- All served payloads remain below their declared size limits.
- Oversized responses are handled safely.
- Stale fallback data is visibly identified.
- The live dashboard can retrieve new remote analysis after an approved deployment.
- No unnecessary full-season payload is downloaded when opening a single matchup.

## 10. P1 — Prediction coverage and reliability

Review prediction coverage across:

- NFL
- CFB
- NBA
- NHL
- CBB

Compare the supported schedule registry with saved predictions.

Implement reliable tracking of:

- Scheduled games
- Prediction generation
- Missing predictions
- Unsupported games
- Blocked predictions
- Postponements
- Cancellations
- Changed opponents
- Confirmed final results
- Pending grading

Prevent supported games from silently disappearing.

All supported upcoming games must either have a valid prediction or an explicit, actionable blocked reason before kickoff.

Do not backfill past missing predictions as genuine prospective results.

Historical coverage gaps should remain documented.

## 11. P1 — Durable prediction revision history

Preserve distinct records for:

- Original prediction
- Subsequent pregame revisions
- Current prediction
- Closing prediction
- Final result
- Grading outcome

Each revision should include:

- Unique revision identifier
- Canonical game identifier
- Model identifier and version
- Prediction timestamp
- Predicted winner
- Raw model probability, where available
- Input validation status
- Relevant source information
- Revision reason

Prevent predictions from being accepted after the actual game start.

Ensure revision history survives application restarts and workflow reruns.

Preserve the original prediction even when subsequent predictions change.

Clearly distinguish original and closing prediction records in the dashboard.

This infrastructure will support our future prediction flip notifications and performance analytics.

## 12. P1 — Workflow security and runtime reliability

Review:

- Dependency versions
- Frozen model runtime requirements
- GitHub Actions permissions
- Secrets handling
- Third-party workflow references
- Workflow failure handling
- Dependency vulnerability scanning
- Unnecessary cross-sport test dependencies

The audit previously encountered HTTP 403 responses when accessing workflow permissions. Do not claim these checks are complete if permissions remain unavailable.

Implement improvements within available access and document anything requiring owner authorization.

Do not expose secrets or change unrelated account settings.

## 13. Dashboard reliability improvements

This phase is not a complete redesign.

Make only necessary presentation changes supporting the infrastructure fixes.

Ensure users can distinguish:

- Valid predictions
- Unreliable confidence
- Unsupported games
- Blocked predictions
- Stale analysis
- Original versus closing predictions
- Live scores versus saved grading

Preserve existing sports tabs, team colors, game cards, navigation, and owner controls.

The dashboard must continue working on desktop and mobile.

## 14. Testing and verification

After each major checkpoint, run the relevant tests.

At the end of Phase 1, run the full appropriate regression suite.

The previous isolated main test suite passed 271 tests. Use that as the historical baseline, not a requirement to keep the test count exactly the same.

Add tests covering:

- NHL missing-data confidence safeguards
- Reversed team identities
- CFB postseason scope
- Semantic no-op commits
- Duplicate grading
- Official score corrections
- Changed opponents
- Prediction revision persistence
- Kickoff locking
- Oversized matchup previews
- Stale data detection
- Historical model and research preservation

Test all five sports.

Test the dashboard at:

- 390px mobile
- 768px tablet
- 1440px desktop

Verify no horizontal overflow, broken navigation, unexplained record discrepancies, or new browser exceptions.

If the hosted dashboard cannot be verified without deploying, clearly distinguish local verification from production verification.

Do not claim that a fix is deployed when it is only implemented locally.

## 15. Implementation checkpoints

Complete work in this order:

Checkpoint 1:
- NHL confidence safeguards
- CFB postseason scope
- Team identity validation
- Historical research protection

Checkpoint 2:
- Semantic persistence
- Grading commit reduction
- Score corrections
- Opponent identity reconciliation

Checkpoint 3:
- Matchup preview architecture
- Prediction coverage
- Prediction revision history
- Workflow and runtime reliability

Checkpoint 4:
- Dashboard reliability updates
- Complete regression testing
- Preservation verification
- Pull request preparation

Commit completed, tested checkpoints to the development branch.

If blocked, document the issue and proceed with independent work. Do not bypass safety checks merely to complete a checkpoint.

## 16. Final deliverables

Create:

`reports/bp_sports_2_0_implementation/`

Include:

- `PHASE_1_PROGRESS.md`
- `PHASE_1_SUMMARY.md`
- `CHANGELOG.md`
- `TEST_RESULTS.md`
- `PRESERVATION_VERIFICATION.md`
- `REMAINING_ISSUES.md`
- `PHASE_2_HANDOFF.md`
- `ROLLBACK_PLAN.md`

Provide a consolidated final report containing:

1. Every issue identified in Phase 1.
2. Whether each issue was fixed, partially fixed, or blocked.
3. What changed technically.
4. Measured improvements where available.
5. Test results.
6. Historical forecast and model preservation results.
7. Remaining risks.
8. Branch, commit, and pull request information.
9. Deployment verification status.
10. Recommended next steps.

Prepare Phase 1 for review and approval.

Do not begin Phase 2 model training, merge production changes, or deploy without my approval.

Begin implementation now. Work continuously through the checkpoints rather than simply returning another proposed plan.