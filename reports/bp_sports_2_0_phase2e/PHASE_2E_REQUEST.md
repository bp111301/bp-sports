# B.P. Sports 2.0 — Phase 2E: Controlled Implementation and Activation

Repository: `bp111301/bp-sports`

Phase 1 is deployed and verified. Phases 2A through 2D have completed their research and implementation assignments.

We have developed richer datasets, experimental models, prospective collection tools, immutable observation storage, shadow prediction infrastructure, and performance monitoring. However, the new prospective infrastructure remains inactive.

The objective of Phase 2E is to safely transition eligible research infrastructure into continuous operation so that B.P. Sports can accumulate trustworthy prospective data while we begin Phase 3 product development.

Act as a senior production reliability engineer, sports data engineer, machine learning operations engineer, and software architect.

This is an implementation and controlled rollout assignment, not another broad model research project.

## 1. Authorization and boundaries

I authorize:

- Implementation of eligible research data collection infrastructure.
- Verification of provider usage and retention rights.
- Configuration and testing of available private storage.
- Activation of eligible automated data collectors after all required safety, storage, source-policy, and resource checks pass.
- Collection health monitoring and recovery mechanisms.
- Expanded NHL live feature pipeline verification.
- Preparation and validation of prospective performance reporting.
- Controlled deployment of approved data collection infrastructure.

This authorization does not permit:

- Purchasing subscriptions, APIs, or cloud resources.
- Accepting new licensing agreements on my behalf.
- Making restricted data publicly accessible.
- Activating the NHL shadow challenger without separate approval.
- Promoting any challenger into production.
- Modifying existing frozen model weights or specifications.
- Overwriting historical forecasts or evaluations.
- Beginning Phase 3 dashboard development.

If external purchases, binding agreements, owner credentials, or additional account permissions are required, document the specific decision needed and continue independent work.

## 2. Review previous implementation

Review Phase 2D reports, particularly:

- `EXECUTIVE_SUMMARY.md`
- `OWNER_APPROVAL_CHECKLIST.md`
- `NHL_SHADOW_READINESS.md`
- `LIVE_FEATURE_PARITY.md`
- `SOURCE_COLLECTOR_REGISTRY.md`
- `COLLECTOR_VALIDATION.md`
- `WORKFLOW_ACTIVATION_PLAN.md`
- `STORAGE_AND_RESOURCE_REPORT.md`
- `PROSPECTIVE_DATA_ARCHITECTURE.md`
- `PROSPECTIVE_EVALUATION_PROTOCOL.md`
- `PHASE_3_HANDOFF.md`
- `ROLLBACK_PLAN.md`

Locate all Phase 2D code, manifests, disabled workflow configurations, registry implementations, and supporting evidence.

Do not rebuild infrastructure that already exists and passed testing.

Verify the latest production and research branch states before making changes.

Create an isolated Phase 2E implementation branch.

## 3. Preserve all existing work

The following safeguards remain mandatory:

- Preserve every frozen production model.
- Preserve original historical predictions and evaluations.
- Preserve all existing challenger records.
- Preserve Phase 2A, 2B, 2C, and 2D research artifacts.
- Preserve Phase 1 production functionality.
- Do not introduce data leakage.
- Do not invent historical publication timestamps.
- Do not use postgame information as pregame inputs.
- Do not retroactively classify operational smoke predictions as qualification forecasts.
- Do not bypass unresolved identity quarantines.
- Do not disable existing confidence safeguards.
- Do not perform destructive Git operations.
- Do not expose credentials or restricted source content.

Legitimate new forecasts and grading records created by existing production workflows must remain intact.

## 4. Work efficiently and continuously

We are operating under Codex usage limits.

- Reuse existing implementations and cached datasets.
- Avoid repeating completed model experiments.
- Use targeted regression tests during development.
- Run full regression tests at release checkpoints.
- Parallelize independent tasks where appropriate.
- Continue through independent checkpoints without repeatedly asking for approval.
- Document blockers and continue other eligible work.

Create:

`reports/bp_sports_2_0_implementation/PHASE_2E_PROGRESS.md`

Update it after every meaningful checkpoint with completed tasks, test results, modified files, commits, activation status, blockers, and exact resume instructions.

## 5. P0 — Private durable research storage

Phase 2D identified private durable storage as a prerequisite for unattended collection.

The selected-scope estimates were:

- Approximately 125 requests per day.
- Approximately 1.19 GB monthly transfer.
- Approximately 0.24–2.37 GB monthly physical raw storage, excluding additional database, receipt, and backup overhead.
- Approximately 540–1,620 monthly runner wall minutes.

These are estimates, not verified account usage or billed costs.

Investigate suitable storage using:

- Existing available private infrastructure.
- Private object storage where already available.
- Private repositories where appropriate and permitted.
- Local durable storage with reliable backup, if operationally suitable.
- Other existing no-cost storage options.

Evaluate:

- Privacy
- Durability
- Backup and recovery
- Access controls
- Encryption
- Storage limits
- Retention policies
- Estimated monthly growth
- Restore procedures
- Availability during unattended execution
- Provider redistribution restrictions
- Integration complexity
- Actual account quotas and potential costs

Do not assume GitHub Actions ephemeral storage is durable.

Do not store restricted provider content in the existing public repository.

Prefer the simplest reliable solution that does not introduce unexpected expenses.

Implement and test:

- Immutable raw payload storage
- Content-addressed objects
- Observation database persistence
- Source receipt preservation
- Backup creation
- Restore verification
- Access restrictions
- Incremental storage
- Data deduplication

Perform an actual restore test using non-sensitive research data.

If suitable durable private storage cannot be established without additional approval, explicitly block unattended activation rather than pretending storage is reliable.

## 6. P0 — Source rights and usage verification

Review every proposed collector before activation.

Verify current source policies concerning:

- Automated access
- Research usage
- Data retention
- Redistribution
- Publication of derived statistics
- Rate limits
- Authentication requirements
- Commercial restrictions

Create a source approval registry identifying:

- Source
- Permitted endpoints
- Allowed collection scope
- Allowed polling frequency
- Allowed retained fields
- Private versus public storage requirements
- Retention restrictions
- Verification evidence
- Approval status

Classify sources as:

- Approved for automated collection
- Approved with restrictions
- Manual collection only
- Unverified
- Requires licensing or owner approval
- Not permitted

Do not interpret successful HTTP access as permission to automate collection or redistribute data.

Exclude unresolved or restricted sources from automated schedules.

Do not purchase access or accept binding agreements.

## 7. P0 — Activate eligible data collectors

Phase 2D operationally exercised collectors across all five sports and captured 447 semantic observations.

Those bounded tests do not establish continuous operational reliability.

Prepare a controlled rollout for eligible collectors only.

### NHL

Prioritize:

- Official schedules
- Completed-game play-by-play
- Shot geometry
- Manpower information
- Team and game identities
- Completed goalie performance
- Event data availability
- Source revisions

Do not activate unverified goalie announcement collectors.

### NBA

Prioritize:

- Permitted injury status observations
- Official injury document receipts
- Player identifiers
- Schedule information
- Availability observations where verified

Do not falsely classify provider statuses as official confirmed availability.

Preserve unresolved player crosswalk and roster limitations.

### NFL

Prioritize:

- Official injury and practice reports
- Quarterback status
- Offensive-line status
- Player participation observations
- Schedule changes

Keep unknown game statuses explicitly unknown.

Do not activate blocked weather sources or unverified crosswalks.

### CFB

Prioritize:

- Verified team affiliations
- Team statistics
- Schedule observations
- Venue and identity information
- Reliable roster observations where available

Do not activate unsupported bowl predictions.

### CBB

Prioritize:

- Schedule and event identities
- Venue observations
- Team affiliations
- Team statistics
- Roster observations where verified

Provider venue labels must not be treated as independently verified neutral-site classifications.

### Collector activation requirements

Before activating an individual collector:

1. Verify source rights.
2. Verify private durable storage.
3. Verify real current-source acquisition.
4. Verify observation schemas.
5. Verify entity identities.
6. Verify timestamp handling.
7. Verify deduplication.
8. Verify error recovery.
9. Verify resource requirements.
10. Verify isolation from production forecasts.
11. Verify monitoring and rollback controls.

Eligible collectors may be activated under this assignment.

Collectors that fail any required gate must remain disabled, with explicit reasons.

## 8. Scheduling and resource management

Design efficient sport-specific collection schedules.

Use event-aware polling and avoid collecting unnecessary information when sports are inactive.

Account for:

- Game schedules
- Pregame announcement windows
- Injury report publication patterns
- Game completion
- Source update frequency
- Existing source rate limits
- Available runner quotas
- Storage growth
- Retry overhead

Verify actual account limits where permissions allow.

Do not exceed free resource limits or introduce paid usage without approval.

If account limits cannot be verified, use a controlled manual pilot or a reliably enforced conservative resource ceiling. Do not assume unattended execution is free.

Implement:

- Maximum requests per run
- Maximum requests per day
- Maximum execution time
- Bounded retry attempts
- Exponential backoff
- Concurrency protection
- Failure isolation
- Duplicate run prevention
- Storage growth monitoring
- Resource usage reporting

Avoid recreating the timestamp-only commit churn fixed during Phase 1.

Preserve semantic observation history while managing poll receipts efficiently and within approved retention policies.

## 9. P0 — Collection health monitoring and recovery

Implement a research infrastructure health monitor.

Track:

- Last successful collection
- Last attempted collection
- Current source freshness
- Source availability
- Collector failures
- Consecutive failures
- Schema changes
- Identity conflicts
- Missing data
- Storage capacity
- Resource consumption
- Duplicate observation rate
- Collection coverage

Distinguish:

- Healthy
- Delayed
- Stale
- Temporarily unavailable
- Blocked
- Disabled
- Under review

A failed poll must not update the last-success timestamp.

Implement recovery mechanisms for:

- Temporary API failures
- Rate limiting
- Interrupted downloads
- Partial writes
- Concurrent writers
- Storage failures
- Invalid responses
- Unexpected schema changes

Do not repeatedly notify for unchanged incidents.

Record incident opening, meaningful status changes, and recovery.

Prepare owner-visible summaries using available authorized reporting mechanisms.

Do not introduce external notification services or costs without approval.

## 10. P0 — Expand NHL live feature verification

The Phase 2D NHL compatibility envelope successfully generated a genuine future-game operational smoke prediction.

Verified smoke:

- St. Louis at Boston
- Boston challenger probability: 65.525%
- Boston research-control probability: 62.525%
- Prediction created before the game cutoff
- Candidate-plus-control local inference: 1.229 ms

This proves bounded operational feasibility, not model accuracy or full-scope readiness.

The original Phase 2C validator remains blocked by historical versus current Utah identity differences. The separately versioned compatibility adapter must remain distinct.

Do not modify existing candidate weights, feature formulas, ordering, or normalization.

Expand verification across the eligible NHL schedule.

For each upcoming eligible game, record:

- Canonical game identifier
- Team identities
- Required prior games
- Available prior games
- Required event observations
- Source freshness
- Shot-quality feature availability
- Manpower feature availability
- Missingness
- Input validation results
- Candidate inference feasibility
- Research-control inference feasibility
- Blocked reasons

Test multiple slates and operational conditions where available.

Include:

- All supported teams
- Home and away matchups
- Current Utah identity handling
- Back-to-back games
- Newly completed prior games
- Missing event observations
- Stale sources
- Partial source failures
- Postponed games
- Changed opponents
- Duplicate observations

Do not force predictions for games with invalid inputs.

Establish whether at least 95% of the predeclared eligible scope can support valid inference.

Report the denominator, excluded games, blocked reasons, observation duration, and confidence limits where appropriate.

Do not manufacture multiple-day evidence if insufficient calendar time has passed.

## 11. NHL Gate B readiness

Reassess the compatibility candidate against all shadow-testing requirements.

Verify:

- Locked model weights and artifacts
- Separately versioned compatibility adapter
- Historical-to-live feature parity
- Authoritative current identities
- Valid prediction cutoffs
- Source rights
- Approved private durable retention
- Continuous source freshness
- Recovery behavior
- Defensible probability behavior
- Missing-data safeguards
- Expected coverage of at least 95% within the declared scope
- Operationally acceptable inference cost
- Comparable research control
- Predeclared prospective evaluation protocol
- Resource requirements
- Rollback readiness

If all requirements pass, prepare an explicit recommendation for separate owner-approved NHL shadow activation.

If requirements remain incomplete, identify the exact unresolved gates.

Do not activate the NHL challenger automatically.

Do not retrain the model to manufacture a qualification result.

## 12. Prospective evaluation infrastructure

Connect eligible data collection to the existing isolated observation and evaluation infrastructure.

Prepare:

- Immutable prediction storage
- Model version tracking
- Actual pregame creation timestamps
- Canonical game identity
- Feature manifests
- Source receipts
- Candidate and control pairing
- Final-only grading
- Official correction handling
- Coverage tracking
- Calibration reporting
- Initial and closing prediction comparisons
- Daily and weekly summaries

Research prediction records must remain separate from official public model records.

Do not activate an unapproved candidate.

Where no candidate has been approved, report the infrastructure as ready or inactive rather than generating artificial performance results.

Preserve operational smoke forecasts as operational records, not qualification data.

## 13. Production isolation and integration

Verify that new collection infrastructure does not interfere with:

- NFL V4 generation
- CFB V1 generation
- NBA primary predictions
- NHL frozen reference predictions
- CBB frozen predictions and existing challengers
- Live score refreshes
- Final grading
- Dashboard loading
- Historical preservation
- Existing workflow schedules
- Phase 1 semantic persistence

Use separate storage paths, workflow identities, and research namespaces.

Review the remaining concurrent-writer and watchdog overlap risks from Phase 1.

Avoid introducing new main-branch writer contention.

Make necessary narrowly scoped reliability fixes where they are directly related to Phase 2E.

Do not begin unrelated infrastructure redesign.

## 14. Controlled rollout

Roll out approved collectors incrementally:

1. Validate storage and restore.
2. Verify source permissions.
3. Complete bounded manual collection.
4. Review resource measurements.
5. Activate the lowest-risk eligible collector.
6. Verify successful acquisition, persistence, deduplication, monitoring, and restart recovery.
7. Activate additional eligible collectors incrementally.
8. Verify isolation from existing production prediction workflows.
9. Document actual activation status.

Use reviewable pull requests and normal CI checks.

Only merge the specifically authorized collector, monitoring, and operational integration changes after required checks pass.

Do not merge historical research experiments or model promotions.

Do not bypass failed checks or branch protections.

If eligibility, account permissions, storage, or source rights remain unresolved, stop that specific rollout and document the owner decision required.

## 15. Regression testing and preservation

Phase 2D baseline:

- 619 passing main regression tests.
- 46 passing legacy research checks.
- 325 preserved frozen artifact entries.
- 25 preserved historical ledger paths.
- 3,724 preserved inherited files.

Run appropriate regression tests and add coverage for:

- Private storage persistence
- Backup and restore
- Source-policy enforcement
- Activation gates
- Schedule handling
- Resource caps
- Collector deduplication
- Concurrent observations
- Restart recovery
- Failed-poll freshness
- Source outages
- Rate limiting
- Partial writes
- Monitoring transitions
- NHL live feature parity
- NHL scope coverage
- Missingness safeguards
- Candidate artifact preservation
- Existing production isolation
- Rollback procedures

Verify actual current-source operations separately from fixture tests.

Run fresh preservation checks across all affected branches.

Do not claim continuous reliability from brief smoke testing.

## 16. Rollback plan

Prepare a safe rollback procedure for every activated collector.

Rollback must support:

- Disabling an individual collector.
- Disabling collection schedules.
- Preserving observations already acquired.
- Preserving legitimate production forecasts and grades.
- Restoring previous code behavior.
- Recovering storage from backup.
- Revalidating existing production workflows.

Never hard-reset main or restore old complete data trees.

Do not delete newly collected source evidence merely to reverse an implementation.

Test rollback and restart behavior using isolated non-production data.

## 17. Phase 3 handoff

Prepare clean read-only interfaces for Phase 3.

Provide structured data supporting:

- Model versions
- Season records
- Rolling performance
- Confidence calibration
- Prediction histories
- Prediction flips
- Coverage
- Source freshness
- Collector health
- Experimental candidate status
- Historical grading
- Prospective research comparisons

Clearly distinguish:

- Production models
- Existing challengers
- Inactive research candidates
- Operational smoke forecasts
- Approved prospective shadow models
- Blocked data sources

Phase 3 must be able to proceed independently of unfinished model qualification.

Do not modify the public dashboard design during Phase 2E.

## 18. Implementation checkpoints

### Checkpoint 1 — Storage and source authorization

- Review inherited infrastructure.
- Establish private durable storage.
- Test backup and restore.
- Verify source permissions.
- Verify resource limits.

### Checkpoint 2 — Collector implementation

- Integrate eligible collectors.
- Enforce source scopes.
- Test acquisition and persistence.
- Implement monitoring and recovery.

### Checkpoint 3 — NHL operational validation

- Expand live feature verification.
- Measure eligible-scope coverage.
- Verify identities, freshness and recovery.
- Reassess Gate B.

### Checkpoint 4 — Controlled activation

- Activate eligible collectors incrementally.
- Verify actual storage and monitoring.
- Confirm production isolation.
- Record remaining disabled collectors.

### Checkpoint 5 — Final validation

- Run regression tests.
- Verify historical preservation.
- Verify rollback readiness.
- Produce operational reports.
- Prepare Phase 3 handoff.

Continue through independent checkpoints without unnecessary interruptions.

Do not wait for weeks of prospective outcomes before completing this implementation assignment.

## 19. Deliverables

Create:

`reports/bp_sports_2_0_phase2e/`

Include:

- `EXECUTIVE_SUMMARY.md`
- `STORAGE_IMPLEMENTATION.md`
- `SOURCE_APPROVAL_REGISTRY.md`
- `COLLECTOR_ACTIVATION_REPORT.md`
- `COLLECTION_HEALTH_MONITORING.md`
- `RESOURCE_USAGE_REPORT.md`
- `NHL_SCOPE_VALIDATION.md`
- `NHL_GATE_B_ASSESSMENT.md`
- `PRODUCTION_ISOLATION.md`
- `PRESERVATION_VERIFICATION.md`
- `TEST_RESULTS.md`
- `DEPLOYMENT_REPORT.md`
- `ROLLBACK_PLAN.md`
- `REMAINING_BLOCKERS.md`
- `OWNER_APPROVAL_CHECKLIST.md`
- `PHASE_3_HANDOFF.md`

Include compact machine-readable operational evidence.

Create a shareable ZIP archive excluding large raw datasets, restricted content, secrets, and credentials.

## 20. Final response

Provide a consolidated implementation report directly in the Codex conversation.

Include a table showing:

- Sport
- Eligible collectors
- Activated collectors
- Disabled collectors
- Actual current-source observations
- Storage verification
- Monitoring status
- Remaining blockers

Explicitly answer:

1. Is private durable storage operational?
2. Was backup and restore verified?
3. Which sources are approved for automated collection?
4. Which collectors are actually running automatically?
5. Which collectors remain disabled and why?
6. What are the actual or estimated resource requirements?
7. Could any unexpected costs occur?
8. Is collection health monitoring operational?
9. Has NHL live feature verification expanded beyond one game?
10. What percentage of the declared NHL scope supports valid inference?
11. Does the NHL candidate now satisfy Gate B?
12. Is separate NHL shadow activation approval recommended?
13. Are all frozen models and historical records preserved?
14. Are existing production workflows functioning correctly?
15. Is Phase 3 ready to begin?
16. What owner decisions remain outstanding?

Provide branch, commit, pull request, deployment and test references.

Clearly distinguish implementation, activation, operational smoke verification, and sustained reliability.

Do not claim a component is activated merely because its code exists.

Do not begin Phase 3 or promote any model.

The objective is to leave B.P. Sports with eligible research data collection running automatically, trustworthy data accumulating over time, appropriate monitoring enabled, and the platform ready for Phase 3 development.

Begin implementation immediately. Do not simply return another proposal.