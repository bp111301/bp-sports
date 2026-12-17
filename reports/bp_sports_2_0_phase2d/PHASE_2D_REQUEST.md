# B.P. Sports 2.0 — Phase 2D: Prospective Data Collection, Shadow Readiness and Independent Validation

Repository: `bp111301/bp-sports`

We are beginning Phase 2D of B.P. Sports 2.0.

Previous phases:

- Phase 0: Comprehensive audit completed.
- Phase 1: Infrastructure stabilization implemented, deployed, and verified.
- Phase 2A: Initial model research completed.
- Phase 2B: Advanced historical data acquisition and feature engineering completed.
- Phase 2C: Targeted challenger development completed.

Phase 2C identified a promising NHL shot-quality research candidate, but no new challenger currently satisfies shadow-testing or production-promotion requirements.

We are now shifting from broad historical experimentation toward reliable prospective data collection, live feature verification, operational readiness, and independent model evaluation.

Act as a senior machine learning engineer, sports data engineer, quantitative researcher, and production reliability engineer.

## 1. Review previous work

Review the Phase 2C reports, particularly:

- `EXECUTIVE_SUMMARY.md`
- `NHL_SHOT_QUALITY_RESEARCH.md`
- `NHL_CHALLENGER_RESEARCH.md`
- `CHALLENGER_QUALIFICATION.md`
- `PROSPECTIVE_CAPTURE_IMPLEMENTATION.md`
- `PROSPECTIVE_VALIDATION_PLAN.md`
- `SHADOW_TESTING_PROPOSAL.md`
- `PHASE_2D_HANDOFF.md`
- `PRESERVATION_VERIFICATION.md`
- `TEST_RESULTS.md`
- `REMAINING_LIMITATIONS.md`

Also review the Phase 2B point-in-time architecture and source contracts.

Identify the existing Phase 2C branch, frozen candidate artifacts, collector implementations, local data manifests, and unresolved readiness requirements.

Do not unnecessarily repeat previous audits or model tournaments.

Create an isolated Phase 2D development branch.

## 2. Non-negotiable safeguards

- Preserve all existing frozen production models and weights.
- Preserve every original historical prediction and evaluation.
- Preserve all Phase 2A, 2B, and 2C research artifacts.
- Do not overwrite unfavorable research results.
- Do not introduce data leakage.
- Do not invent historical publication timestamps.
- Do not reconstruct missing historical forecasts and label them prospective.
- Do not promote challengers without independent prospective evidence.
- Do not bypass Phase 1 identity, confidence, or data-integrity safeguards.
- Do not modify existing production prediction logic.
- Do not purchase APIs, subscriptions, or cloud resources without approval.
- Respect provider licensing, terms, access restrictions, and rate limits.
- Do not expose credentials or restricted provider data.
- Do not merge production changes without approval.

This assignment authorizes implementation, permitted source acquisition, local testing, and preparation of isolated collection and shadow-testing infrastructure.

New scheduled workflows and shadow prediction activation require separate owner approval after their readiness report is complete.

## 3. Usage efficiency and continuity

We want to complete the implementation portion of Phase 2D efficiently.

- Reuse existing collectors and validated infrastructure.
- Avoid repeated downloads of unchanged data.
- Avoid retraining previously unsuccessful models.
- Prioritize operationally useful implementations over excessive documentation.
- Use deterministic fixtures for regression testing.
- Parallelize independent sport-specific tasks where practical.
- Stop pursuing inaccessible or unsuitable sources.
- Continue automatically through independent checkpoints.
- Do not stop after each task to request approval.
- Document blockers and continue other work.

Create:

`reports/bp_sports_2_0_implementation/PHASE_2D_PROGRESS.md`

Record:

- Completed work
- Modified files
- Source integrations
- Collector status
- Test results
- Candidate readiness
- Commit references
- Remaining tasks
- Blockers
- Exact resume instructions

Update this file after every meaningful checkpoint.

## 4. Establish current research decisions

Use the following Phase 2C results as context.

| Sport | Matched control | Representative challenger | Paired accuracy gain | Decision |
|---|---:|---:|---:|---|
| NHL | 57.47% | 62.64% | +5.17pp | Prioritize operational validation |
| NBA | 65.68% | 65.43% | -0.24pp | Preserve existing model |
| NFL | 74.44% | 68.89% | -5.56pp | Preserve V4 |
| CFB | 67.76% | 69.74% | +1.97pp | Retain research hypothesis |
| CBB | 67.54% | 60.86% | -6.69pp | Preserve existing models |

These are constrained development results, not prospective comparisons against frozen production models.

Do not treat the NHL improvement as proven production superiority.

No broad new model tournament is authorized during Phase 2D.

## 5. P0 — NHL shot-quality challenger readiness

The NHL shot-quality candidate is our highest-priority experimental model.

Phase 2C results:

- Development accuracy: 62.64%
- Matched research control: 57.47%
- Paired accuracy improvement: +5.17 percentage points
- Reported 95% interval: +1.94 to +6.67 percentage points
- Brier score: 0.23493
- Log loss: 0.66305
- Evaluation games: 174
- Development coverage: 100%

The paired Brier improvement remains statistically inconclusive, and historical source-vintage uncertainty remains unresolved.

### 5.1 Preserve the existing research candidate

Locate and verify:

- Shot-quality estimator weights
- Shot-quality feature definitions
- Training configuration
- Chronological training cutoff
- Team-level feature construction
- Game prediction model
- Research control model
- Raw probability outputs
- Dataset manifests
- Evaluation results
- Dependency versions
- SHA256 hashes

Do not retrain or modify this candidate simply to improve previously reported results.

If new changes are required, create a separately versioned candidate and document the reasons.

### 5.2 Establish live NHL event acquisition

Using permitted sources, implement or complete acquisition of:

- Official completed-game event data
- Shot coordinates
- Shot classifications
- Shot distances and angles
- Manpower situations
- Prior-event context
- Team identities
- Game identities
- Game completion status
- Goalie observations
- Source acquisition and first-observed timestamps

Verify that required event fields are available for current games.

Use completed prior games only when constructing future-game features.

A game's shot outcomes must never enter that game's pregame prediction.

### 5.3 Verify historical-to-live feature parity

Compare live feature construction with the Phase 2C training feature definitions.

Verify:

- Identical feature names
- Identical units
- Identical orientation rules
- Identical shot classifications
- Identical missingness handling
- Identical aggregation windows
- Identical normalization
- Identical model input ordering
- Compatible source schemas
- Compatible runtime dependencies

Use archived replay and current permitted samples.

Report any feature distribution shifts or schema discrepancies.

Do not assume that because historical data exists, the same feature is available during live inference.

### 5.4 Verify operational inference

Perform isolated local inference using the frozen shot-quality candidate where required live inputs are valid.

Record:

- Model version
- Input data hashes
- Feature timestamps
- Prediction cutoff
- Generated probabilities
- Runtime
- Memory usage
- Input validation status
- Missingness status

Any genuine future-game prediction produced during this smoke test must retain its actual creation timestamp and be labeled operational testing, not part of an approved qualification cohort.

Do not retroactively select smoke predictions for formal evaluation based on their outcomes.

### 5.5 Robustness tests

Test the candidate under:

- Missing shot coordinates
- Missing event context
- Missing manpower information
- Missing prior games
- Stale source data
- Partial API failures
- Invalid team identities
- Unknown goalies
- Unexpected feature values
- Postponed games
- Changed opponents
- Duplicate source observations

Use validated fallbacks only.

If safe inference is impossible, record an explicit blocked prediction.

Do not substitute arbitrary values or cap confidence merely to conceal instability.

### 5.6 NHL shadow eligibility

Determine whether the candidate satisfies:

- Frozen reproducible model artifacts
- Reliable current feature acquisition
- Verified identity mappings
- Valid prediction cutoffs
- Historical-to-live feature parity
- Defensible probability behavior
- Appropriate missing-data handling
- Operationally acceptable inference cost
- Predeclared prospective evaluation protocol
- Comparable control model availability

If all necessary requirements pass, recommend owner-approved isolated shadow activation.

If any requirement fails, identify the exact blocker and continue collecting eligible data.

Do not activate the challenger automatically.

## 6. Prospective source collection across all five sports

Phase 2C implemented manual collectors and captured 78 current observations, but live announcement collection remains incomplete.

Expand the existing collector infrastructure rather than unnecessarily rebuilding it.

### NHL

Prioritize:

- Official event data availability
- Completed-game shot and manpower data
- Starting-goalie projections
- Confirmed starting-goalie announcements
- Goalie announcement revisions
- Injuries and scratches where legitimate sources exist
- Game schedules
- Team identities
- Source revisions

Distinguish projected, confirmed, and unknown starting-goalie states.

Actual postgame starters cannot be retroactively labeled pregame confirmations.

### NBA

Prioritize:

- Official injury report documents
- Injury status transitions
- First-observed injury status
- Pregame roster observations
- Starting lineup announcements
- Player availability
- Inactive-player information
- Player identity crosswalks
- Historical player profiles updated from prior completed games

Do not treat schedule or player directory observations as confirmed availability.

Do not infer publication times from PDF download times or HTTP metadata.

### NFL

Prioritize:

- Official injury report transitions
- Quarterback availability
- Offensive-line availability
- Practice participation
- Inactive-player announcements
- Player identity crosswalks
- Pregame weather forecasts
- Schedule changes
- International and neutral-site game information

Preserve V4 production behavior.

Missing injury status means unknown, not healthy.

### CFB

Prioritize:

- Quarterback availability
- Verified roster updates
- Coaching changes
- Transfer-related availability where reliable
- Postseason opt-outs where reliable
- Schedule and team identity observations
- Venue information

Do not activate bowl predictions or expand the frozen CFB V1 scope.

Continue collecting future postseason information only where permitted and verifiable.

### CBB

Prioritize:

- Current team affiliations
- Venue identity
- Neutral-site classifications
- Roster observations
- Player availability where reliable
- Schedule changes
- Opponent identity changes
- Current team-efficiency observations

Retain existing CBB challenger records.

Do not clear historical identity or venue quarantines without authoritative evidence.

## 7. Source acceptance and verification

For every collector, establish:

- Provider
- Official source URL
- Access requirements
- Permitted usage
- Redistribution restrictions
- Rate limits
- Expected update frequency
- Available fields
- Publication timestamp availability
- Entity mapping requirements
- Failure behavior
- Storage requirements
- Live acquisition feasibility

Classify collectors as:

- Operationally verified
- Implemented but awaiting real observations
- Fixture-tested only
- Blocked by source access
- Blocked by identity mapping
- Blocked by timestamp uncertainty
- Requires paid access or owner approval

A successful HTTP request does not establish that a source is suitable for prospective model inputs.

Do not claim a collector is operational if it only works against synthetic fixtures.

Do not bypass restrictions or purchase access.

## 8. Immutable prospective observation architecture

Reuse the shared point-in-time contract from Phase 2B.

Every observation must record, where applicable:

- Source identifier
- Source URL
- Canonical event identifier
- Canonical team identifier
- Canonical player identifier
- Raw provider identifier
- Feature or observation type
- Observed value
- Previous observed value
- Effective timestamp
- Source publication timestamp
- First-observed timestamp
- Acquisition timestamp
- Revision timestamp
- Raw payload SHA256
- Source schema version
- Transformation version
- Identity validation status
- Data quality status
- Missingness reason

Preserve publication, acquisition, first-observed, effective, and revision timestamps separately.

When publication time is unknown, retain that uncertainty.

A newly observed value can establish that it was available at the recorded observation time; it cannot prove earlier availability.

Implement:

- Append-only observation history
- Semantic deduplication
- Immutable receipts
- Content hashing
- Source provenance
- Correction records
- As-of retrieval
- Reproducible replay
- Safe handling of concurrent writers

Repeated unchanged polling must not create unnecessary Git commits or duplicate semantic observations.

## 9. Storage and scheduling architecture

Design an efficient collection architecture compatible with our existing GitHub Actions and Streamlit deployment.

Investigate:

- Compressed partitioned storage
- Parquet
- Compact JSON observation manifests
- Incremental updates
- Content-addressed payloads
- Separate research branches
- Appropriate permitted artifact storage

Do not commit unrestricted large raw payloads into main.

Do not place restricted provider content into a public repository.

Preserve required observation evidence without creating uncontrolled repository growth.

For every collector, propose:

- Polling interval
- Active collection windows
- Expected requests per day
- Expected storage growth
- Expected workflow minutes
- Failure retry behavior
- Rate-limit handling
- Concurrency controls
- Cost implications
- Retention requirements

Use sport-specific and event-aware polling schedules rather than polling every source continuously.

Avoid recreating Phase 1's timestamp-only commit problem.

Prepare isolated disabled workflow configurations for review.

Verify that simply committing these files cannot unintentionally activate scheduled collection.

## 10. Prospective prediction registry

Prepare an isolated shadow prediction registry using the Phase 1 revision infrastructure where appropriate.

Each prospective prediction must include:

- Unique prediction identifier
- Candidate model identifier
- Candidate version
- Canonical game identifier
- Scheduled game start
- Actual prediction creation time
- Prediction cutoff
- Predicted winner
- Raw home and away probabilities
- Calibrated probabilities, if separately validated
- Feature manifest hash
- Model artifact hash
- Input validation status
- Missingness status
- Source observations
- Research cohort identifier
- Prediction revision identifier
- Final result
- Grading timestamp

Enforce:

- Prediction creation before actual game start
- Immutable original predictions
- Unique game/model/cutoff combinations
- Append-only revisions
- Final-only grading
- Identity verification
- Duplicate settlement prevention
- Correction provenance

Keep all shadow predictions separate from public production records.

Do not include research-only predictions in the public accuracy totals.

## 11. Independent prospective validation protocol

Before activating any candidate, predeclare its evaluation protocol.

Include:

- Candidate model version
- Frozen artifact hashes
- Evaluation start time
- Eligible game scope
- Prediction cutoff
- Initial prediction definition
- Closing prediction definition
- Revision policy
- Missing-data policy
- Coverage requirements
- Frozen comparison model
- Simple baseline comparison
- Primary evaluation metric
- Secondary evaluation metrics
- Statistical uncertainty method
- Minimum sample size
- Planned interim reporting
- Final evaluation stopping rules
- Candidate failure criteria
- Production promotion requirements

Use the same games and comparable cutoffs when evaluating candidates and controls.

If a control forecast is unavailable, report that limitation rather than inventing a comparison.

Select primary metrics before independent outcomes arrive.

Do not repeatedly inspect results and stop at a conveniently favorable point.

If sequential monitoring is used, apply appropriate statistical safeguards.

Report both conditional matched-cohort performance and overall eligible-game coverage.

Blocked or unavailable predictions must remain visible in coverage reporting.

## 12. Sport-specific prospective research priorities

### NHL

Primary candidate:

- Frozen Phase 2C shot-quality challenger, subject to Gate B readiness.

Comparison models:

- Existing frozen NHL reference where comparable.
- Stable team-rating research control.
- Appropriate constant-probability baseline.

Primary research objective:

Determine whether the shot-quality information produces reliable independent improvement without unacceptable calibration or coverage degradation.

### NBA

Preserve existing models and availability challenger.

Focus on accumulating verified:

- Injury status transitions
- Player availability
- Known pregame rosters
- Replacement-player information

Do not activate new player-profile candidates that failed Phase 2C.

### NFL

Preserve frozen V4.

Collect reliable quarterback and offensive-line observations.

Do not continue unsuccessful QB-count, QB-EPA, or offensive-line model tuning without materially new eligible evidence.

### CFB

Preserve frozen V1 and existing candidates.

Retain the quarterback-history hypothesis for future evaluation when sufficient eligible data becomes available.

Keep unsupported postseason predictions disabled.

### CBB

Retain the existing frozen model and paired challenger.

Continue collecting:

- Verified venue information
- Team affiliations
- Roster observations
- Efficiency updates

The unselected four-factor research variant may remain documented as a future hypothesis.

Do not retrospectively classify it as the preselected Phase 2C winner.

## 13. Prospective performance monitoring

Implement a research-only performance reporting system that can support future Phase 3 analytics.

Track for each active approved candidate:

- Total eligible games
- Predictions created
- Blocked predictions
- Missing predictions
- Coverage
- Graded games
- Wins and losses
- Accuracy
- Brier score
- Log loss
- Calibration error
- Confidence bucket results
- Helpful prediction flips
- Harmful prediction flips
- Initial versus closing performance
- Paired baseline comparisons
- Statistical uncertainty
- Source freshness
- Inference failures

Support:

- Daily summaries
- Weekly summaries
- Rolling 7-day and 30-day views
- Cumulative prospective performance

Early sample summaries must be clearly labeled preliminary.

Do not imply that a short winning streak establishes model superiority.

Prepare machine-readable reporting outputs and local verification.

Do not redesign the public dashboard yet.

## 14. Shadow and production qualification gates

### Gate A — Retained research candidate

Requires:

- Reproducible research artifacts
- Documented hypothesis
- Valid declared development methodology
- Explicit data limitations

### Gate B — Eligible for prospective shadow testing

Requires:

- Locked candidate weights and specification
- Verified current input acquisition
- Historical-to-live feature parity
- Reliable identities
- Valid prediction timestamps
- Defensible probability behavior
- Appropriate missingness handling
- Sufficient expected coverage
- Operationally feasible inference
- Predeclared independent evaluation protocol
- Owner approval before activation

Independent prospective superiority is not required before shadow testing.

However, a candidate must be operationally and scientifically credible enough to justify collecting that evidence.

### Gate C — Eligible for production promotion

Requires:

- Sufficient independent prospective evidence
- Matched comparisons
- Competitive or improved winner accuracy
- Competitive or improved probability quality
- Acceptable calibration
- Acceptable coverage
- Operational reliability
- Appropriate statistical uncertainty
- Historical preservation verification
- Owner approval
- A tested or documented safe rollback process

Do not promote any new candidate during Phase 2D.

## 15. Integration with Phase 3

Prepare the reporting interfaces required for our upcoming dashboard and notification improvements.

Expose structured research and production records that can support:

- Season accuracy
- Rolling performance
- Confidence calibration
- Prediction histories
- Prediction flips
- Model comparisons
- Source freshness
- Coverage status
- Data quality warnings
- Model version labels

Keep research records separate from public production records.

Prepare a Phase 3 handoff explaining how the dashboard can consume these outputs without modifying frozen models or prediction logic.

Phase 3 should be able to proceed while prospective model evaluation continues.

Do not begin the public dashboard redesign during this assignment.

## 16. Operational testing

Add or strengthen tests for:

- Immutable prospective observations
- Timestamp integrity
- Announcement status transitions
- Unknown publication timestamps
- Source schema changes
- Entity identity validation
- Live feature parity
- Shot-quality feature construction
- Kickoff cutoff enforcement
- Shadow prediction immutability
- Duplicate prediction prevention
- Final-only grading
- Paired cohort construction
- Semantic deduplication
- Concurrent writers
- Rate-limit handling
- Provider failures
- Stale inputs
- Missingness safeguards
- Statistical reporting
- Candidate artifact preservation

Run bounded local acquisition tests using permitted current sources.

Distinguish:

- Synthetic fixture verification
- Archived replay verification
- Real current-source verification
- Local inference verification
- Hosted production verification

Do not claim hosted deployment or continuous collection has been verified unless it actually occurred.

## 17. Historical preservation

Run fresh preservation checks covering all affected branches.

Protect:

- Frozen production models
- Historical forecasts
- Historical evaluations
- Source receipts
- Phase 2A artifacts
- Phase 2B artifacts
- Phase 2C artifacts
- Existing challenger records
- Phase 1 production behavior

Legitimate appends by existing production workflows are allowed.

Verify that original prediction values, identities, timestamps, model versions, and evidence remain unchanged.

Do not overwrite existing published research outputs.

## 18. Implementation checkpoints

### Checkpoint 1 — Preparation

- Review Phase 2C handoff.
- Verify candidate artifacts.
- Establish source priorities.
- Verify preservation.
- Create progress documentation.

### Checkpoint 2 — NHL operational readiness

- Establish current event acquisition.
- Verify shot-quality feature construction.
- Verify historical-to-live parity.
- Perform local inference where eligible.
- Test missingness and reliability.
- Assess Gate B readiness.

### Checkpoint 3 — Five-sport source collection

- Expand existing collectors.
- Verify legitimate source access.
- Acquire current observations.
- Validate identities and timestamps.
- Document operational blockers.

### Checkpoint 4 — Prospective infrastructure

- Implement observation storage.
- Implement semantic deduplication.
- Prepare disabled collection workflows.
- Implement isolated shadow prediction registry.
- Establish final-only grading and matched controls.

### Checkpoint 5 — Evaluation and reporting

- Predeclare prospective evaluation protocols.
- Establish candidate qualification requirements.
- Implement performance monitoring.
- Prepare structured reporting interfaces.
- Estimate collection and evaluation resource requirements.

### Checkpoint 6 — Final validation and handoff

- Run regression tests.
- Verify historical preservation.
- Review workflow security and activation safeguards.
- Determine collector readiness.
- Determine NHL shadow readiness.
- Prepare owner approval decisions.
- Prepare Phase 3 handoff.

Continue automatically through independent checkpoints.

If a candidate or source is blocked, do not stop the entire assignment. Continue with eligible work.

## 19. Deliverables

Create:

`reports/bp_sports_2_0_phase2d/`

Include:

- `EXECUTIVE_SUMMARY.md`
- `NHL_SHADOW_READINESS.md`
- `LIVE_FEATURE_PARITY.md`
- `SOURCE_COLLECTOR_REGISTRY.md`
- `PROSPECTIVE_DATA_ARCHITECTURE.md`
- `COLLECTOR_VALIDATION.md`
- `WORKFLOW_ACTIVATION_PLAN.md`
- `SHADOW_PREDICTION_REGISTRY.md`
- `PROSPECTIVE_EVALUATION_PROTOCOL.md`
- `PERFORMANCE_MONITORING.md`
- `CANDIDATE_QUALIFICATION.md`
- `STORAGE_AND_RESOURCE_REPORT.md`
- `PRESERVATION_VERIFICATION.md`
- `TEST_RESULTS.md`
- `REMAINING_LIMITATIONS.md`
- `OWNER_APPROVAL_CHECKLIST.md`
- `PHASE_3_HANDOFF.md`
- `ROLLBACK_PLAN.md`
- `REPRODUCE.md`

Produce machine-readable evidence for:

- Collector status
- Source availability
- Observation counts
- Source timestamp coverage
- Live feature parity
- Candidate artifact manifests
- Input validation results
- Missingness tests
- Local inference tests
- Proposed workflow schedules
- Resource estimates
- Candidate qualification
- Prospective evaluation configurations

Create a shareable ZIP archive containing reports and compact supporting evidence.

Exclude large raw datasets, restricted provider content, credentials, and secrets.

## 20. Final response

Provide a consolidated report in the Codex conversation.

Include a table showing:

- Sport
- Operational collectors
- Newly captured observations
- Verified source availability
- Outstanding source limitations
- Candidate status
- Shadow readiness
- Recommended next action

For NHL, specifically explain:

1. Whether current event data acquisition works.
2. Whether the frozen shot-quality model can construct valid live inputs.
3. Whether historical-to-live feature parity passes.
4. Whether isolated inference works.
5. Whether probability behavior is defensible.
6. Whether missing-data safeguards pass.
7. Whether the candidate satisfies Gate B.
8. Exactly what prevents activation if it does not qualify.

Also report:

- Which collection workflows are ready for owner-approved activation.
- Which collectors remain blocked.
- Estimated requests, storage, workflow minutes, and costs.
- Proposed prospective evaluation sample requirements.
- Historical preservation results.
- Regression test results.
- Branch, commit, and pull request references.
- Remaining risks.
- Rollback readiness.
- Whether Phase 3 development can begin independently.

Provide a concise owner approval checklist separating:

A. Research data collection activation.

B. NHL shadow candidate activation, only if eligible.

C. Future model promotion.

D. Phase 3 development.

Do not combine these into one blanket approval.

Do not activate new scheduled workflows, merge production changes, promote models, or begin Phase 3 without my approval.

The objective is to complete the infrastructure needed for continuous trustworthy data collection and independent model evaluation, without waiting for future games to finish before concluding the implementation assignment.

Begin implementation immediately. Work through the checkpoints rather than returning another proposed plan.