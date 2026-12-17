# B.P. Sports 2.0 — Phase 2C: Advanced Challenger Development

Repository: `bp111301/bp-sports`

We are beginning Phase 2C of B.P. Sports 2.0.

Phase 1 successfully stabilized and deployed the platform. Phase 2A completed initial model research without identifying a qualifying new challenger. Phase 2B acquired substantially richer historical datasets and implemented shared data engineering, source validation, point-in-time contracts, and leakage prevention infrastructure.

Phase 2C must use these newly acquired datasets to conduct targeted, hypothesis-driven challenger development.

Act as a senior machine learning engineer, quantitative sports researcher, data scientist, and sports analytics specialist.

Our goal is to develop genuinely better prediction models while preserving every existing frozen model and historical prediction.

## 1. Review previous work

Review the existing Phase 2A and Phase 2B reports, particularly:

- `EXECUTIVE_SUMMARY.md`
- `FEATURE_READINESS_MATRIX.md`
- `POINT_IN_TIME_ARCHITECTURE.md`
- `PROSPECTIVE_CAPTURE_PLAN.md`
- `PHASE_2C_HANDOFF.md`
- `DATA_COVERAGE_REPORT.md`
- `LEAKAGE_PREVENTION_REPORT.md`
- `PROSPECTIVE_VALIDATION_PLAN.md`
- `EXPERIMENT_REGISTRY.md`
- Individual sport research reports
- Existing acquisition code and dataset manifests
- Existing frozen model specifications

Locate the Phase 2B research branch and its locally acquired datasets.

Verify dataset hashes and manifests before beginning.

Do not unnecessarily repeat the Phase 2A research tournament or Phase 2B acquisition process.

Create an isolated Phase 2C research branch.

## 2. Non-negotiable safeguards

- Do not alter frozen production models, weights, specifications, or calibration artifacts.
- Do not overwrite historical predictions or evaluations.
- Preserve every Phase 2A and Phase 2B research artifact.
- Do not introduce data leakage.
- Do not invent historical publication timestamps.
- Do not use actual target-game participants as pregame roster information.
- Do not use postgame starting-goalie information to simulate pregame announcements.
- Do not use target-game shot outcomes as pregame model inputs.
- Do not use unresolved team or player identities as reliable inputs.
- Do not optimize against previously exposed evaluation periods and call them untouched holdouts.
- Do not fabricate prospective results.
- Do not exclude difficult games merely to improve accuracy.
- Do not promote new challengers into production.
- Do not activate scheduled workflows without approval.
- Do not purchase data subscriptions, APIs, or cloud computing resources without approval.
- Do not alter production dependencies or functionality unnecessarily.

All experiments must have independent version identifiers, reproducible configurations, immutable results, and documented data eligibility.

## 3. Work efficiently and continuously

We are operating under Codex usage limits.

Prioritize meaningful research over unnecessary documentation, repeated scans, and expensive experiments.

- Reuse validated Phase 2B datasets.
- Cache intermediate features.
- Avoid downloading unchanged datasets again.
- Use targeted feature experiments before broad hyperparameter optimization.
- Parallelize independent sports where practical.
- Use local Apple Silicon and CPU resources efficiently.
- Set reasonable memory and compute limits.
- Stop unsuccessful experiment families when evidence indicates insufficient value.
- Continue automatically between checkpoints.
- Do not stop after each model to ask for approval.
- Document blockers and continue independent work.

Create:

`reports/bp_sports_2_0_implementation/PHASE_2C_PROGRESS.md`

Maintain this file throughout development with:

- Completed tasks
- Experiment configurations
- Dataset versions
- Model identifiers
- Results
- Artifact paths
- Commit references
- Remaining tasks
- Blockers
- Exact resume instructions

The next Codex session must be able to resume without repeating completed research.

## 4. Baselines and newly available data

Use the original December 14 prospective audit as a reference, not as a direct comparison against different historical cohorts.

| Sport | Original prospective accuracy | Aspirational target |
|---|---:|---:|
| NHL | 58.76% | 65%+ |
| NBA | 64.79% | 70%+ |
| NFL | 67.38% | 72%+ |
| CFB | 68.65% | 75%+ |
| CBB | 71.44% | 76%+ |

Phase 2B acquired or enriched:

### NHL

- 591 all-team historical games
- 1,182 team-game rows
- 1,243 goalie observations
- Shot geometry
- Manpower exposure
- Prior goalie performance

The retained Seattle pilot and new acquisition contain 635 combined unique cached games.

### NBA

- 3,692 historical games
- 96,689 player-game records
- Three provider-labeled seasons
- Player minutes
- Usage histories
- Replacement-minute research framework

### NFL

- 272 historical regular-season games
- 6,215 injury records
- 201 quarterback injury records
- 1,119 offensive-line injury records
- Quarterback and offensive-line participation histories

### CFB

- 764 historical games
- 753 regular-season targets
- 11 playoff targets
- 2,951 passer-game records
- Team-level quarterback history
- Advanced passing statistics
- Timezone-aware schedules

### CBB

- 6,240 historical games
- 12,480 team-game records
- Possession and efficiency histories
- 717 provider team identifiers, not necessarily verified Division I teams
- 500 separate event samples for venue investigation

These datasets are enriched historical cohorts, not necessarily entirely new games or independent evaluation samples.

All newly acquired historical feature families currently have constrained Category B readiness or lower.

## 5. Establish a strict research and evaluation protocol

Before training, define three separate levels of evidence.

### Level 1 — Exploratory research

May use appropriately labeled retrospective data to investigate hypotheses.

Results cannot establish point-in-time or prospective superiority.

### Level 2 — Constrained chronological development

May use conservatively reconstructed Category B features with explicitly documented assumptions.

Use chronological training, validation, walk-forward evaluation, and train-only preprocessing.

Report remaining historical source-vintage uncertainty.

### Level 3 — Formal independent qualification

Requires verified eligible inputs, locked model specifications, and an unopened evaluation period.

Do not claim this level has been achieved unless the evidence genuinely supports it.

If an untouched historical holdout is unavailable, reserve future outcomes for independent qualification.

Do not reuse known outcomes and call them untouched.

For each sport:

- Create a simple baseline.
- Establish a matched comparison cohort.
- Define prediction cutoffs.
- Record feature eligibility.
- Define experimental hypotheses before training.
- Establish stopping rules.
- Define candidate selection criteria.
- Separate calibration data from evaluation data.
- Record all meaningful experiments, including failures.

Use paired comparisons on identical games whenever possible.

## 6. P0 — NHL independent shot-quality and team-rating research

NHL remains our weakest probability model.

Original prospective results:

- Accuracy: 58.76%
- Brier score: 0.2729
- Log loss: 0.9404

Phase 2A representative challenger:

- Diagnostic accuracy: 54.42%
- Brier score: 0.2504
- Log loss: 0.6943

These results use different cohorts and are not a direct head-to-head comparison.

Phase 2B did not acquire licensed, reliable third-party expected-goals or goals-saved-above-expected data.

We now have event geometry and manpower information that may support an independent shot-quality model.

### Experiment NHL-A — Independent shot-quality model

Investigate whether the available event data supports developing our own expected-goal-style shot-quality estimator.

Potential features:

- Shot distance
- Shot angle
- Shot location
- Shot type
- Manpower situation
- Period
- Rebound indicators
- Rush indicators
- Previous-event location
- Previous-event timing
- Shooter position where reliably available
- Other legitimate event-context information

Only use features available immediately before or at the shot being evaluated, excluding information revealing the outcome.

Do not use goal-specific fields that are unavailable for unsuccessful shots.

Validate rink-coordinate orientation, event identity, shot classifications, and missingness.

Define the target explicitly.

If the dataset only supports unblocked attempts, do not present the estimator as covering all shot attempts.

Evaluate:

- Regularized logistic regression
- Generalized additive or nonlinear statistical models
- Gradient boosting where justified

Use simple models first.

Train the shot-quality estimator on earlier games and evaluate later games.

For constructing team-level historical shot-quality aggregates, use chronologically appropriate estimator versions or time-safe out-of-fold estimates.

Never train an estimator on future shot outcomes and then apply it to earlier team features as though those estimates were available historically.

Clearly label independently estimated shot-quality metrics as research estimates, not established commercial xG or GSAx statistics.

If the available dataset cannot support a credible shot-quality estimator, document the limitations and proceed with geometry-based features instead.

### Experiment NHL-B — Stable team-rating control

Develop a transparent team-rating model incorporating:

- Dynamic team strength
- Opponent strength
- Home-ice advantage
- Rest
- Back-to-back games
- Recent results
- Goal differential
- Regression toward league averages
- Early-season uncertainty

Establish a strong control before adding advanced event features.

### Experiment NHL-C — Geometry and manpower challenger

Evaluate whether the following improve the team-rating control:

- Prior shot-distance distributions
- Prior shot-angle distributions
- Dangerous shot-location rates
- Even-strength shot differential
- Power-play shot generation
- Penalty-kill shot suppression
- Manpower exposure
- Independent shot-quality estimates, if validated
- Opponent-adjusted shot quality
- Recent versus longer-term performance

Conduct targeted feature ablations.

### Experiment NHL-D — Goalie-aware challenger

Evaluate:

- Prior goalie save percentage
- Recent goalie performance
- Historical workload
- Goalie rest
- Team-level goalie strength
- Projected starter distributions
- Confirmed starter information only where legitimately timestamped

Separate unknown, projected, and confirmed starter scenarios.

Do not substitute actual postgame starters for historical pregame projections.

If starter identity is unknown, investigate a validated team-level or probabilistic goalie fallback.

### Experiment NHL-E — Missingness and calibration

Test qualifying candidates against:

- Missing power-play data
- Missing penalty-kill data
- Unknown goalie
- Missing event geometry
- Stale statistics
- Invalid identities
- Partial provider failures
- Documented Seattle incident conditions

Evaluate whether probability estimates remain finite, reasonable, and appropriately uncertain.

Do not merely cap percentages to hide model instability.

### NHL goals

- Seek winner accuracy of 65% or higher, recognizing that this may not be achievable.
- Seek Brier below 0.25.
- Seek log loss below 0.6931.
- Demonstrate value over a stable rating baseline.
- Avoid extreme unjustified confidence.
- Demonstrate reliable missing-data handling.
- Maintain honest coverage.

Do not claim NHL is fixed unless the evidence supports that conclusion.

## 7. NBA player-impact and rotation-aware challengers

Phase 2B acquired 96,689 player-game records.

We should now investigate whether player-level information can improve team-level predictions.

### Experiment NBA-A — Team-only control

Establish a strong chronological baseline using:

- Elo or equivalent ratings
- Offensive efficiency
- Defensive efficiency
- Net rating
- Rest
- Home-court advantage
- Opponent strength

### Experiment NBA-B — Historical player profiles

Construct player profiles using only prior completed games:

- Minutes
- Usage
- Scoring efficiency
- Rebounding
- Assists
- Turnovers
- Shooting efficiency
- Role stability
- Recent performance
- Experience
- Other validated historical player statistics

Use regression toward appropriate population averages for players with limited samples.

Do not assume box-score contributions directly measure causal player impact.

### Experiment NBA-C — Known-roster strength

Investigate whether a verified or conservatively reconstructed pregame roster can improve team-level predictions.

Do not use actual target-game participants to define the pregame roster.

If roster information is unavailable, explicitly classify the experiment as blocked or constrained.

### Experiment NBA-D — Replacement-minute framework

Develop a research approach for estimating:

- Expected minutes
- Expected available rotation
- Minutes potentially lost through absences
- Replacement-player minutes
- Replacement-player quality
- Changes in expected team offensive and defensive performance

Avoid counting absences twice when recent team ratings already reflect them.

Any fitted impact or minute-allocation model must use earlier training games only.

Do not invent injury probabilities for questionable or doubtful players.

### Experiment NBA-E — Player availability adjustment

Where verified availability observations exist, compare:

- Team-only predictions
- Known-roster predictions
- Availability-adjusted predictions
- Rotation-adjusted predictions

Measure whether adjustments improve Brier score and log loss as well as winner accuracy.

Investigate why previous injury adjustments failed to demonstrate consistent value.

Keep unavailable historical lineup announcements and publication clocks as explicit blockers.

## 8. NFL quarterback and offensive-line research

The original NFL V4 model remains a strong foundation.

Phase 2B acquired 272 historical regular-season games and substantially expanded player participation and injury information.

### Experiment NFL-A — Stable control

Reproduce an appropriate team-level efficiency or rating baseline on the matched development cohort.

Where frozen V4 forecasts are available for the same games and cutoffs, compare directly.

Otherwise clearly label the comparison as a different research control.

### Experiment NFL-B — Quarterback quality

Test the separate incremental value of:

- Prior quarterback efficiency
- EPA
- Success rate
- Recent passing performance
- Rushing contribution
- Sack avoidance
- Starting experience
- Backup quarterback quality where reliable

Only use quarterback identities available before the relevant prediction cutoff.

### Experiment NFL-C — Offensive-line quality

Investigate:

- Prior line participation
- Line continuity
- Returning starters
- Historical snap-count profiles
- Pass protection
- Opponent pass-rush strength
- Recent changes in line composition

Do not use actual target-game offensive-line participation as a pregame feature.

### Experiment NFL-D — Availability adjustments

Investigate quarterback and offensive-line availability separately.

The Phase 2B injury data has missingness, publication-clock uncertainty, and unresolved identifier crosswalks.

Do not name-join incompatible player IDs without verification.

Missing injury status means unknown, not healthy.

Evaluate injury-related hypotheses only when eligible identity and timing evidence supports them.

### Experiment NFL-E — Combined challenger

Combine feature families only after demonstrating their individual value.

Avoid fitting overly complex models to a single 272-game cohort.

Use chronological evaluation and regularization.

If independent historical seasons cannot be acquired or verified, acknowledge the resulting limits on model selection and statistical confidence.

## 9. College football quarterback and opponent-adjusted efficiency research

Phase 2A identified a small quarterback-history and calibration signal.

Phase 2B acquired 2,951 passer-game records across the available 2024 cohort.

### Experiment CFB-A — Stable team-rating control

Establish a comparable regular-season baseline using:

- Team strength
- Home-field advantage
- Opponent strength
- Recent performance
- Conference strength where verified

### Experiment CFB-B — Team-level quarterback history

Use eligible team-level prior passing information:

- Passing attempts
- Completions
- Passing yards
- Touchdowns
- Interceptions
- Sacks
- Prior efficiency
- Quarterback participation counts

Stable individual quarterback identifiers are unavailable in the acquired archive.

Do not fabricate individual-player histories from ambiguous records.

### Experiment CFB-C — Advanced passing efficiency

Investigate retrospective EPA and CPOE separately.

The model vintages behind these metrics remain unverified.

Classify resulting experiments as constrained development or exploratory research.

Do not treat these retrospective metrics as verified point-in-time features.

### Experiment CFB-D — Opponent-adjusted efficiency

Investigate whether adjusting offensive and defensive performance for opponent strength improves predictions.

All opponent ratings and normalization parameters must be constructed chronologically.

Avoid using end-of-season team strength ratings to predict earlier games.

### Experiment CFB-E — Separate quarterback signal from calibration

Phase 2A combined quarterback history and Platt calibration.

Evaluate separately:

- Baseline
- Baseline plus calibration
- Baseline plus quarterback history
- Baseline plus quarterback history and calibration

Determine whether any improvement is attributable to additional information, calibration, or both.

### CFB postseason policy

Keep frozen CFB V1 regular-season scope unchanged.

Phase 2B did not establish reliable opt-out, transfer, or postseason roster histories.

Do not activate bowl predictions.

Playoff records must be identified and treated according to their separately declared research scope.

Preserve the unresolved Indiana/UCLA feature ownership quarantine.

## 10. College basketball advanced efficiency research

CBB has our highest original prospective accuracy and a promising existing challenger.

Phase 2A strict paired results:

- Existing challenger accuracy: 74.60%
- Paired control accuracy: 74.18%
- Challenger Brier: 0.16218
- Control Brier: 0.16924
- Matched games: 1,890

The accuracy improvement remains statistically inconclusive.

Phase 2B acquired 6,240 historical games containing 12,480 team-game rows.

### Experiment CBB-A — Reproducible efficiency baseline

Construct chronological:

- Offensive efficiency
- Defensive efficiency
- Net efficiency
- Possession estimates
- Effective field goal percentage
- Turnover rates
- Offensive rebounding rates
- Defensive rebounding rates
- Free throw rates

Document feature definitions and source limitations.

### Experiment CBB-B — Opponent-adjusted ratings

Develop and test opponent-adjusted offensive and defensive ratings.

Compare against:

- Unadjusted efficiency
- Elo
- Existing frozen controls
- Existing challengers where matched forecasts exist

Ensure ratings exclude future games and use only previously available information.

### Experiment CBB-C — Early-season uncertainty

Investigate:

- Small-sample shrinkage
- Prior-season team strength
- Regression toward conference or population averages
- Returning production where verified
- New-team uncertainty
- Rating stabilization over the season

Do not invent roster continuity information where historical records are unavailable.

### Experiment CBB-D — Venue sensitivity

The previous challenger struggled in neutral-site games.

Phase 2B found:

- All 500 strictly reviewed source-sample venue classifications remain unknown without dated affiliation evidence.
- All 312 provider-neutral frozen records already had zero home advantage.

Do not assume the neutral-site weakness is simply caused by incorrectly applying home-court advantage.

Investigate:

- Provider-labeled venue strata
- Verified venue subsets where available
- Sensitivity to uncertain venue classification
- Differences in team strength and tournament composition
- Rating performance in closely matched games

Clearly distinguish provider labels from verified historical venue classifications.

Do not clear unresolved opponent or orientation incidents without authoritative evidence.

### Experiment CBB-E — Existing challenger comparison

Retain the existing CBB challenger as an important comparator.

Do not replace it merely because a new algorithm produces a favorable result on a different cohort.

Evaluate whether newly constructed efficiency features provide incremental predictive value.

## 11. Confidence calibration

Evaluate probability calibration for all serious candidates.

Consider:

- Platt scaling
- Isotonic regression where sufficient data exists
- Beta calibration
- Regularized calibration
- Appropriate shrinkage toward uncertainty

Fit calibrators using separate chronological calibration data.

Do not use the final evaluation set to fit or select calibration transformations.

Report:

- Raw and calibrated Brier score
- Raw and calibrated log loss
- Calibration slope
- Calibration intercept
- Expected calibration error
- Confidence bucket accuracy
- Reliability curves
- Sample sizes
- Confidence intervals
- Stability across time periods

Preserve raw model probabilities and version calibration artifacts separately.

Do not artificially inflate confidence percentages.

Do not claim that calibration repairs invalid underlying input data.

## 12. Targeted experiment limits

Phase 2A already conducted numerous experiments without finding a qualifying upgrade.

Phase 2C must avoid repeating that broad approach.

For each sport:

1. Establish a strong simple baseline.
2. Test newly acquired feature families individually.
3. Retain only features showing credible development value.
4. Compare a limited number of appropriate model families.
5. Evaluate missingness and calibration.
6. Freeze promising candidates before independent evaluation.

Prefer regularized logistic regression, rating models, and carefully justified boosting models.

Use larger hyperparameter searches only when preliminary results justify additional computation.

Maintain a finite experiment registry and stopping rules.

Do not continuously tune exposed historical datasets until an attractive result appears.

## 13. Evaluation metrics and statistical analysis

For every experiment, report:

- Winner accuracy
- Wins and losses
- Brier score
- Log loss
- Calibration error
- Coverage
- Missingness
- Sample size
- Matched baseline performance
- Paired improvement
- Confidence intervals
- Performance by season or chronological block
- Performance by confidence level
- Performance under missing data
- Inference cost
- Training cost

Use appropriate paired statistical methods.

Account for repeated teams and temporal dependence where practical.

Clearly distinguish:

- Observed prospective accuracy
- Reconstructed historical performance
- Constrained development performance
- Previously exposed diagnostic performance
- Untouched independent evaluation

Report unfavorable results as thoroughly as favorable results.

Do not directly compare percentages from substantially different cohorts as evidence of improvement.

## 14. Prepare prospective source capture

This is a critical parallel assignment.

Phase 2B established that historical publication and source-vintage evidence is a major bottleneck.

Implement isolated, research-only capture mechanisms for:

### NHL

- Starting-goalie projections
- Confirmed starter announcements
- Advanced team-statistics observations
- Event-data availability
- Source revisions

### NBA

- Injury reports
- Injury-status transitions
- Pregame roster observations
- Lineup announcements
- Player availability
- Source publication and first-observed times

### NFL

- Injury-report transitions
- Quarterback availability
- Offensive-line availability
- Inactive-player announcements
- Pregame weather forecasts where available

### CFB

- Quarterback availability
- Roster updates
- Coaching changes
- Verified postseason availability information where accessible

### CBB

- Roster observations
- Venue classification evidence
- Team affiliations
- Player availability where available

For every accepted observation, record:

- Canonical entity identifier
- Game identifier
- Source
- Source URL
- Raw payload hash
- Original value
- Revised value
- Publication timestamp when genuinely available
- First-observed timestamp
- Acquisition timestamp
- Data quality status
- Identity validation status

Preserve immutable observation history.

Deduplicate unchanged observations.

Avoid unnecessary Git commits and repository growth.

Follow Phase 1 semantic persistence safeguards.

Use only permitted sources.

Perform bounded local acquisition smoke tests and verify that observations can be stored and replayed correctly.

Prepare production-independent scheduled capture configurations, but do not activate them without explicit approval.

Data collection is separate from challenger prediction activation.

## 15. Establish separate qualification gates

Do not confuse shadow-testing eligibility with production-promotion eligibility.

### Gate A — Research candidate

A candidate may be retained for additional research when:

- Its hypothesis is reasonable.
- Its artifacts are reproducible.
- Its data limitations are documented.
- Its experiments are scientifically valid for their declared evidence level.

### Gate B — Prospective shadow-testing eligibility

A candidate may be proposed for isolated prospective testing when:

- Model specifications and weights are locked.
- Required live input sources are verified.
- Feature identities and timestamps are reliable.
- Development performance provides a reasonable basis for testing.
- Probability behavior is defensible.
- Missing-data handling is acceptable.
- Inference is operationally feasible.
- Coverage expectations are documented.
- The prospective evaluation protocol is established before future outcomes arrive.

A candidate does not need already-proven prospective superiority to be proposed for shadow testing. Prospective testing is how that evidence is collected.

However, weak or unreliable candidates should not be proposed simply because we want more models.

Constrained historical development alone cannot establish formal superiority.

### Gate C — Production promotion

Production promotion requires:

- Independent prospective evidence.
- Sufficient matched game samples.
- Competitive or superior probability quality.
- Acceptable calibration.
- Comparable coverage.
- Operational reliability.
- Documented statistical uncertainty.
- Preservation verification.
- Owner approval.
- A rollback plan.

Do not promote any candidate during Phase 2C.

## 16. Prospective evaluation design

For every proposed shadow candidate, establish:

- Frozen model version
- Prediction start date
- Eligible game scope
- Prediction cutoff
- Required feature sources
- Missing-data policy
- Original prediction policy
- Pregame revision policy
- Comparison baseline
- Minimum sample requirements
- Expected observation period
- Statistical stopping rules
- Success criteria
- Failure criteria
- Promotion criteria
- Rollback criteria

Estimate sample requirements using realistic expected effects, paired discordance, game frequency, and statistical uncertainty.

Small improvements may require thousands of games to establish confidently.

Do not promise qualification within an arbitrary number of weeks.

Prepare separate shadow ledgers that do not alter existing public prediction records.

Do not activate new shadow workflows without my approval.

## 17. Preservation and testing

Phase 2B baseline:

- 477 main regression tests passed.
- 46 legacy research tests passed.
- 325 frozen model/evaluation entries preserved.
- 25 historical ledger paths protected.
- 195 Phase 2A artifacts preserved.

Verify that these protections remain intact.

Add tests covering:

- Chronological shot-quality training
- Time-safe historical feature generation
- Target-game outcome leakage
- Player participation leakage
- Pregame roster eligibility
- Starting-goalie eligibility
- Opponent-adjusted rating construction
- Quarterback history
- Offensive-line participation
- Missing-data fallback
- Calibration separation
- Immutable experiment outputs
- Prospective observation capture
- Observation deduplication
- Source timestamp validation
- Candidate specification freezing
- Historical record preservation

Verify all affected branches using fresh snapshots.

Existing production workflows may legitimately append new records. Distinguish legitimate appends from changes to original forecasts and protected artifacts.

Do not modify production dependencies to accommodate experimental models.

## 18. Implementation checkpoints

### Checkpoint 1 — Research preparation

- Verify Phase 2B datasets and manifests.
- Review feature readiness.
- Establish evaluation protocols.
- Define hypotheses and stopping rules.
- Verify preservation.

### Checkpoint 2 — NHL

- Investigate independent shot-quality estimation.
- Establish strong team-rating controls.
- Test geometry and manpower features.
- Investigate goalie-aware features.
- Evaluate robustness and calibration.

### Checkpoint 3 — NBA

- Construct historical player profiles.
- Evaluate known-roster feasibility.
- Research replacement-minute estimates.
- Compare team-only and player-aware candidates.

### Checkpoint 4 — NFL and CFB

- Investigate quarterback features.
- Investigate offensive-line features.
- Test opponent-adjusted efficiency.
- Separate calibration improvements from feature improvements.

### Checkpoint 5 — CBB

- Construct advanced efficiency ratings.
- Test opponent adjustments.
- Investigate early-season uncertainty.
- Compare against existing challengers.

### Checkpoint 6 — Prospective source capture

- Implement isolated observation collectors.
- Perform bounded local smoke tests.
- Verify immutable receipts and deduplication.
- Prepare scheduled capture proposals.
- Document unresolved source access and licensing issues.

### Checkpoint 7 — Final candidate assessment

- Complete calibration and robustness studies.
- Evaluate candidate qualification gates.
- Freeze eligible research bundles.
- Prepare shadow-testing proposals.
- Run regression tests.
- Verify historical preservation.
- Produce final reports.

Continue automatically through independent checkpoints.

Do not stop merely because a particular sport or model fails to demonstrate improvement.

## 19. Deliverables

Create:

`reports/bp_sports_2_0_phase2c/`

Include:

- `EXECUTIVE_SUMMARY.md`
- `RESEARCH_METHODOLOGY.md`
- `BASELINE_COMPARISON.md`
- `NHL_SHOT_QUALITY_RESEARCH.md`
- `NHL_CHALLENGER_RESEARCH.md`
- `NBA_PLAYER_IMPACT_RESEARCH.md`
- `NFL_QB_LINE_RESEARCH.md`
- `CFB_QB_EFFICIENCY_RESEARCH.md`
- `CBB_ADVANCED_EFFICIENCY_RESEARCH.md`
- `FEATURE_ABLATION_REPORT.md`
- `CONFIDENCE_CALIBRATION.md`
- `MISSINGNESS_ROBUSTNESS.md`
- `EXPERIMENT_REGISTRY.md`
- `CHALLENGER_QUALIFICATION.md`
- `PROSPECTIVE_CAPTURE_IMPLEMENTATION.md`
- `PROSPECTIVE_VALIDATION_PLAN.md`
- `SHADOW_TESTING_PROPOSAL.md`
- `PRESERVATION_VERIFICATION.md`
- `TEST_RESULTS.md`
- `REMAINING_LIMITATIONS.md`
- `PHASE_2D_HANDOFF.md`
- `REPRODUCE.md`

Produce machine-readable evidence for:

- Model comparisons
- Feature ablations
- Paired results
- Dataset manifests
- Calibration results
- Statistical uncertainty
- Missingness sensitivity
- Coverage
- Experiment configurations
- Candidate qualification
- Prospective capture schemas
- Source observation smoke tests

Preserve all research outputs in immutable versioned paths.

Create a shareable ZIP archive containing reports and compact supporting evidence.

Exclude raw large datasets, restricted provider content, credentials, secrets, and unrelated artifacts.

## 20. Final response

Provide a consolidated report directly in the Codex conversation.

Include a comparison table showing:

- Sport
- Existing frozen model
- Original prospective accuracy
- Matched development baseline
- New challenger
- Development accuracy
- Paired accuracy improvement
- Brier score
- Log loss
- Sample size
- Coverage
- Statistical uncertainty
- Data eligibility
- Research qualification
- Shadow-testing eligibility

Clearly identify unavailable independent holdout results.

Also explain:

1. Whether independent NHL shot-quality estimation was feasible.
2. Whether NHL geometry and manpower features added measurable value.
3. Whether NHL probability behavior improved.
4. Whether NBA player profiles and replacement-minute features added value.
5. Whether NFL quarterback and offensive-line features independently improved predictions.
6. Whether CFB quarterback history added value beyond calibration.
7. Whether CBB opponent-adjusted efficiency improved performance.
8. Which experiments failed.
9. Which candidates qualify for additional research.
10. Which candidates justify prospective shadow testing.
11. Which prospective data collectors are implemented and locally verified.
12. Which collectors are ready for owner-approved activation.
13. Remaining source, licensing, publication-clock, and data-quality blockers.
14. Historical preservation results.
15. Regression test results.
16. Branch, commit, artifact, and pull request references.
17. Recommended Phase 2D next steps.

Do not merge production changes, promote models, activate new scheduled workflows, or begin Phase 3 without my approval.

The purpose of Phase 2C is to determine whether our newly acquired information can produce genuinely better prediction models and prepare a credible independent evaluation process.

We are not looking for artificially impressive accuracy numbers. We are looking for evidence of sustainable improvement.

Begin implementation and research immediately. Work continuously through the checkpoints rather than simply returning another proposal.