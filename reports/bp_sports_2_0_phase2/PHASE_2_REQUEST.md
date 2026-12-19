# B.P. Sports 2.0 — Phase 2: Model Research, Optimization and Intelligence

Phase 1 has been successfully implemented, merged, deployed, and verified. We are now beginning Phase 2, focused on substantially improving prediction performance, probability calibration, feature quality, and pregame decision-making across all five sports.

Repository: `bp111301/bp-sports`

Act as a senior machine learning engineer, sports analytics researcher, data scientist, and quantitative model developer.

Our objective is to build genuinely superior prediction models through rigorous, leakage-safe research rather than artificially improving reported accuracy.

## 1. Review existing work

Before beginning, review the existing audit reports and Phase 1 implementation documentation, particularly:

- `PHASE_1_DEPLOYMENT_REPORT.md`
- `PHASE_2_HANDOFF.md`
- `MODEL_PERFORMANCE.md`
- `CONFIDENCE_ANALYSIS.md`
- `PREDICTION_FLIP_ANALYSIS.md`
- `REFINEMENT_ROADMAP.md`
- Existing frozen model specifications
- Existing challenger research
- Historical prospective prediction ledgers
- New prediction revision and provenance infrastructure

Do not unnecessarily repeat the completed system audit.

Phase 1 established:

- 358 passing main regression tests
- 42 passing confidence/research tests
- 325 preserved model/evaluation artifact entries across six branches
- Zero historical preservation errors
- Successful production smoke tests across all five sports
- Verified hosted deployment
- Durable prediction revision infrastructure
- Input validation and confidence safeguards
- Versioned research output protection

Use these safeguards as the foundation for Phase 2.

## 2. Non-negotiable rules

- Do not modify frozen production models, weights, specifications, or evaluations.
- Do not overwrite existing historical predictions.
- Do not overwrite previously published research results.
- Do not introduce data leakage.
- Do not train using information unavailable at the actual prediction timestamp.
- Do not retroactively classify backtested forecasts as prospective predictions.
- Do not use unresolved team identities or uncertain feature ownership as trustworthy inputs.
- Do not artificially manipulate confidence or accuracy.
- Do not cherry-pick favorable evaluation periods.
- Do not remove difficult games from evaluation to inflate performance.
- Do not repeatedly optimize against the final holdout dataset.
- Do not promote any challenger into production without explicit approval.
- Do not alter unrelated production functionality.
- Do not bypass Phase 1 preservation and input-validation safeguards.

All new models must have unique version identifiers, independent artifacts, reproducible training configurations, and versioned research outputs.

Create isolated research branches as appropriate.

## 3. Usage efficiency and continuity

We are working within Codex usage limits and want to complete as much meaningful research as possible in one or two development days.

Work efficiently:

- Reuse existing verified datasets and cached features where appropriate.
- Avoid repeated downloads of unchanged historical data.
- Avoid unnecessary full-repository scans.
- Use targeted experiments before expensive hyperparameter searches.
- Parallelize independent sport-specific research where practical.
- Use available local CPU and Apple Silicon acceleration where genuinely beneficial.
- Benchmark training approaches rather than assuming GPU acceleration is always faster.
- Set sensible compute and memory limits.
- Avoid paid APIs or unexpected cloud computing expenses without approval.
- Stop unproductive experiment families when evidence shows little potential.
- Continue automatically through the research checkpoints.
- Do not stop after each individual model to ask for permission.
- If a sport or feature is blocked, document the blocker and continue with independent research.

Create:

`reports/bp_sports_2_0_implementation/PHASE_2_PROGRESS.md`

Update this file after every meaningful checkpoint with:

- Completed work
- Experiments performed
- Dataset versions
- Model identifiers
- Results
- Artifact locations
- Commit references
- Remaining tasks
- Blockers
- Exact resume instructions

If Codex usage runs out, the next session must be able to resume without repeating completed experiments.

## 4. Establish comparable model baselines

Use the December 14 audit as the original prospective baseline:

| Sport | Accuracy | Wins | Losses | Brier | Log loss |
|---|---:|---:|---:|---:|---:|
| NFL | 67.38% | 95 | 46 | 0.2097 | 0.6058 |
| CFB | 68.65% | 346 | 158 | 0.2089 | 0.6067 |
| NBA | 64.79% | 230 | 125 | 0.2215 | 0.6346 |
| NHL | 58.76% | 285 | 200 | 0.2729 | 0.9404 |
| CBB | 71.44% | 1318 | 527 | 0.1863 | 0.5488 |

Collect updated prospective results without overwriting the original audit snapshot.

For every challenger, compare against:

- Existing frozen model
- Always-home baseline
- Elo or equivalent team-rating baseline
- Simple logistic regression baseline
- Market-implied probabilities, only if contemporaneous archived odds are legitimately available
- Existing challengers where comparable

Clearly separate:

- Training performance
- Validation performance
- Untouched holdout performance
- Walk-forward backtesting
- Genuine prospective performance

Use identical game cohorts and prediction timestamps for paired comparisons.

Report excluded games and coverage differences.

## 5. Research methodology

Use a disciplined model development framework across all sports.

Evaluate appropriate algorithms, including:

- Logistic regression
- Elo-based models
- Gradient boosting
- XGBoost
- LightGBM
- CatBoost
- Random forest
- Regularized statistical models
- Sport-specific rating systems
- Carefully validated ensembles

Do not assume that a more complex model is superior.

Use:

- Chronological training and validation splits
- Rolling or expanding walk-forward validation
- Season-based holdout periods
- Point-in-time feature construction
- Train-only preprocessing and imputation
- Feature ablation studies
- Limited and reproducible hyperparameter optimization
- Probability calibration using separate chronological calibration data
- Reproducible random seeds

Maintain an untouched final holdout dataset that is not used for model selection or repeated optimization.

Record all meaningful experiment attempts, including unsuccessful ones.

For each candidate, evaluate:

- Winner accuracy
- Brier score
- Log loss
- Expected calibration error
- Calibration slope and intercept where appropriate
- Confidence bucket performance
- Prediction coverage
- Missing-feature robustness
- Performance by season
- Performance by confidence level
- Stability across validation windows
- Paired performance against the existing model
- Statistical uncertainty
- Training and inference cost

Use paired bootstrap intervals or other appropriate paired statistical methods, accounting for dependencies between games where practical.

Evaluate whether improvements are consistent or driven by a single favorable period.

## 6. P0 — NHL model redevelopment

NHL is our highest-priority research project.

Existing audit results:

- Accuracy: 58.76%
- Brier score: 0.2729
- Log loss: 0.9404
- Predictions rated 90%+ confidence: 41 wins and 38 losses
- Average confidence in that bucket: 99.22%
- Actual winning percentage: 51.90%

The existing NHL probability model performed worse than constant 50/50 probabilities under Brier score and log loss.

Phase 1 fixed the presentation safeguards but did not repair the underlying model.

### NHL feature investigation

Evaluate available point-in-time features:

- Expected goals for and against
- Five-on-five expected goal differential
- Corsi and Fenwick metrics
- High-danger scoring chances
- Shot quality
- Shooting percentage
- Save percentage
- PDO and regression-to-mean indicators
- Power-play efficiency
- Penalty-kill efficiency
- Goalie save percentage
- Goals saved above expected
- Confirmed versus projected starting goalies
- Goalie workload
- Rest days
- Back-to-back games
- Travel distance and time-zone changes
- Home-ice advantage
- Injuries and scratches
- Recent team performance
- Strength of schedule
- Opponent-adjusted team efficiency
- Regulation, overtime and shootout outcome handling

Only use features with verified historical availability and correct ownership.

### NHL challenger families

Develop and evaluate multiple distinct challenger approaches:

A. Regularized logistic regression using reliable team efficiency features.

B. Dynamic Elo-style model incorporating opponent strength, home ice, and rest.

C. Gradient-boosted model using validated advanced team statistics.

D. Goalie-aware challenger using point-in-time projected or confirmed starter information.

E. Missingness-robust challenger using explicit missing-data indicators, validated imputation, and reliable feature subsets.

F. Calibrated ensemble of qualifying models, only if individual models demonstrate complementary value.

### Missing-data safeguards

Investigate the documented Seattle missing-power-play-feature incident.

Test each NHL challenger against:

- Missing power-play statistics
- Missing penalty-kill statistics
- Unknown starting goalies
- Missing recent game data
- Invalid team identities
- Extreme feature values
- Stale inputs
- Partial source failures
- Previously documented production incidents

Measure how model probabilities respond when individual feature families become unavailable.

Unresolved or compromised inputs must fail safely or produce an explicitly limited prediction through a separately validated fallback.

Do not silently substitute arbitrary values.

### NHL research goals

Aspirational winner accuracy target: 65% or higher.

Minimum research expectations:

- Demonstrate improvement over the existing probability model.
- Seek Brier score below 0.25 and log loss below 0.6931 on representative holdouts.
- Compare against stronger team-rating baselines, not only 50/50 probabilities.
- Eliminate unjustified extreme confidence behavior.
- Demonstrate robustness to missing inputs.
- Maintain honest prediction coverage.

If the 65% target is not achievable with the available evidence, report the actual best supported results.

## 7. NBA model optimization

Existing audit accuracy: 64.79%.

Aspirational target: 70% or higher.

Investigate:

- Offensive and defensive ratings
- Net rating
- Pace
- Effective field goal percentage
- True shooting percentage
- Rebounding efficiency
- Turnover rates
- Free throw rates
- Starting lineup availability
- Player-level impact
- Injuries
- Expected minutes
- Rotation changes
- Rest days
- Back-to-back games
- Three games in four nights
- Travel distance
- Time-zone changes
- Home-court advantage
- Strength of schedule
- Recent opponent-adjusted performance

Evaluate whether historical injury and lineup data have sufficient point-in-time provenance.

Develop and compare:

- Improved team-efficiency model
- Player-availability challenger
- Rest and travel challenger
- Lineup-aware model, if data supports it
- Calibrated ensemble

The audit found that injury-aware displayed selections slightly reduced paired winner accuracy.

Investigate whether:

- Player impact is overestimated.
- Injuries are counted twice.
- Replacement-player performance is ignored.
- Team ratings already incorporate absences.
- Late injury reports introduce unnecessary prediction flips.
- Injury availability probabilities are treated incorrectly.

Compare team-only and injury-adjusted predictions on identical games at equivalent timestamps.

Do not use final starting lineups to backtest predictions that would have been generated earlier.

## 8. College football model optimization

Existing audit accuracy: 68.65%.

Aspirational target: 75% or higher.

Investigate:

- Offensive and defensive EPA
- Success rates
- Explosive-play rates
- Offensive line performance
- Pressure and sack rates
- Quarterback performance
- Quarterback availability
- Rushing and passing efficiency
- Red-zone efficiency
- Third-down conversions
- Turnover tendencies
- Special teams
- Penalties
- Strength of schedule
- Opponent-adjusted efficiency
- Conference strength
- Home-field advantage
- Neutral-site games
- Weather
- Rest and travel
- Coaching changes
- Rivalry games

Develop new regular-season challengers without altering frozen CFB V1 or existing candidates.

Explicitly exclude or quarantine unresolved identity cases, including the documented Indiana/UCLA feature ownership issue.

### Separate postseason research

The frozen CFB V1 model does not support bowl games.

Do not expand its scope.

Investigate whether a separate postseason model is feasible using historical:

- Bowl game results
- Neutral-site performance
- Transfer portal departures
- NFL draft opt-outs
- Coaching changes
- Roster availability
- Motivation-related variables only where objectively measurable
- Extended rest periods
- Conference strength

Keep postseason research and evaluation separate from regular-season models.

If reliable historical roster availability is insufficient, document that limitation and leave postseason predictions unsupported in production.

Do not create a bowl model merely to populate the dashboard.

## 9. NFL model optimization

Existing audit accuracy: 67.38%.

Aspirational target: 72% or higher.

The existing NFL model has a strong advantage over its home-pick baseline. Improvements should build upon that foundation rather than unnecessarily replacing it.

Investigate:

- Offensive and defensive EPA
- Success rate
- Early-down efficiency
- Explosive-play rates
- Quarterback EPA and efficiency
- Passing and rushing efficiency
- Offensive line availability
- Pressure rates
- Sack rates
- Turnover regression
- Red-zone efficiency
- Third-down conversions
- Special teams
- Injuries and player availability
- Weather
- Rest advantages
- Travel
- International games
- Home-field advantage
- Divisional matchups
- Strength of schedule
- Recent opponent-adjusted performance

Conduct feature ablations on existing model inputs.

Investigate whether certain features are:

- Redundant
- Unstable
- Overweighted
- Poorly calibrated
- Sensitive to small samples

Develop several statistically justified challengers.

Consider quarterback and offensive-line adjustments separately before combining them.

Assess whether adding complexity improves actual performance or simply increases overfitting.

## 10. College basketball model optimization

Existing audit accuracy: 71.44%.

Aspirational target: 76% or higher.

The existing paired challenger achieved 74.32% versus 73.84% for its paired control, a nine-win advantage across 1,846 games.

Do not treat this small advantage as sufficient evidence for promotion.

Investigate:

- Adjusted offensive and defensive efficiency
- Pace
- Effective field goal percentage
- Turnover rates
- Offensive and defensive rebounding
- Free throw rates
- Strength of schedule
- Conference strength
- Nonconference competition
- Home-court advantage
- Neutral-site games
- Rest days
- Travel
- Roster continuity
- Returning production
- Transfer portal additions
- Player availability
- Experience
- Opponent-adjusted recent performance
- Early-season rating uncertainty

Evaluate existing CBB challengers before building unnecessary replacements.

Investigate whether performance is disproportionately driven by easy home favorites.

Compare against:

- Always-home baseline
- Team-rating baseline
- Strong favorite baseline when legitimate contemporaneous odds exist
- Existing paired control
- Existing challenger models

Analyze performance across:

- Conference games
- Nonconference games
- Neutral-site games
- Early-season games
- Closely matched teams
- Large strength mismatches
- Lower-coverage teams

Quarantine unresolved opponent and orientation cases.

## 11. Confidence calibration across all five sports

Confidence must represent a defensible estimated probability, not an arbitrary score.

Evaluate:

- Platt scaling
- Isotonic regression
- Beta calibration
- Temperature scaling where appropriate
- Regularized calibration approaches

Fit calibrators only on appropriate chronological calibration samples.

Do not fit calibration transformations on the final evaluation set.

Use separate versioned calibration artifacts and preserve original raw model outputs.

Report:

- Raw versus calibrated Brier score
- Raw versus calibrated log loss
- Calibration curves
- Confidence bucket accuracy
- Expected calibration error
- Calibration stability over time
- Sample sizes and uncertainty intervals

Evaluate confidence ranges such as:

- 50–59%
- 60–69%
- 70–79%
- 80–89%
- 90–100%

Do not assume these thresholds are automatically meaningful for every sport.

Determine sport-specific confidence interpretation from the evidence.

When there are insufficient samples to justify a confidence claim, explicitly report that limitation.

Do not hide low-confidence games from model accuracy reporting.

## 12. Pregame prediction revision optimization

The audit found no demonstrated winner-accuracy benefit from current pregame revisions:

- NFL: 95 initial wins versus 94 final wins on 141 games
- CFB: 234 initial wins versus 234 final wins on 328 games
- NBA: 231 team-model wins versus 230 displayed-selection wins on 355 games
- NHL: 121 control wins versus 120 confirmed-goalie wins on 192 games

Investigate why pregame adjustments are failing to demonstrate value.

Evaluate:

- Original versus revised probabilities
- Helpful versus harmful prediction flips
- Injury report timing
- Lineup information
- Goalie confirmations
- Feature changes
- Confidence changes
- Data source reliability
- Excessive sensitivity to small input changes

Research evidence-based revision strategies, including:

- No-change control
- Full model refresh
- Probability blending
- Validated player-availability adjustments
- Uncertainty-aware updates
- Flip thresholds selected using validation data only

Do not assume every new data update should change the predicted winner.

Compare all revision strategies on paired chronological datasets.

Measure:

- Winner accuracy
- Brier score
- Log loss
- Flip frequency
- Helpful flips
- Harmful flips
- Coverage
- Calibration

The Phase 1 revision registry should support future prospective evaluation.

Do not represent reconstructed historical revisions as genuinely observed pregame captures.

## 13. Feature quality and data availability

Build a sport-specific feature inventory.

For every proposed feature, document:

- Source
- Definition
- Historical availability
- Timestamp semantics
- Update frequency
- Missingness rate
- Team or player identity mapping
- Known reliability issues
- Licensing or access limitations
- Whether it can be reproduced during live inference

Classify features as:

- Production-ready
- Research-ready
- Insufficient historical evidence
- Unreliable
- Unavailable

Prefer reliable predictive features over large quantities of weak or unverifiable data.

Do not build models that depend on information unavailable during normal production operation.

## 14. Challenger selection and prospective testing

Do not select winners solely by highest observed accuracy.

Define challenger qualification criteria before opening the final holdout.

Candidates should demonstrate:

- Competitive or improved paired winner accuracy
- Improved probability quality or a justified tradeoff
- Reliable calibration
- Comparable prediction coverage
- Stability across chronological validation periods
- Missing-data robustness
- Acceptable inference performance
- Reproducible results
- Verified point-in-time features
- Compatibility with the existing architecture

Account for multiple experiments and selection bias.

If a challenger qualifies, prepare a frozen research bundle containing:

- Model weights
- Model specification
- Feature schema
- Training code reference
- Training dataset manifest
- Evaluation dataset manifest
- Calibration artifact
- Dependency versions
- Random seeds
- Evaluation results
- Known limitations
- Input validation requirements
- SHA256 hashes

Prepare isolated shadow-mode capture configurations for qualifying candidates.

Do not activate new production or shadow workflows without approval.

When no challenger qualifies, retain the existing model and explain what additional research is required.

Do not manufacture a winning challenger.

## 15. Prospective evaluation and promotion framework

Design a clear promotion process for every sport.

For each proposed challenger, recommend:

- Minimum prospective game sample
- Minimum observation period
- Matched evaluation cohort
- Baseline comparison
- Probability-quality requirements
- Coverage requirements
- Calibration requirements
- Statistical uncertainty thresholds
- Operational reliability requirements
- Rollback criteria

Base recommended sample sizes on observed variance, expected improvement, game frequency, and statistical power rather than arbitrary calendar durations.

Distinguish preliminary evidence from promotion-quality evidence.

A high-performing backtest is not proof that a model will outperform prospectively.

## 16. Operational safeguards

Phase 1 identified residual limitations that must remain visible:

- Unresolved NHL, CFB and CBB source identities
- Hosted Python and pandas runtime differences
- Overlapping watchdog workflows
- Concurrent GitHub writers
- Missing owner-level security permissions
- Historical forecast gaps
- Limited archived injury, lineup and betting-odds data

Do not disable existing safeguards to make research easier.

Ensure candidate training and inference do not interfere with the production dashboard or existing model generation.

Verify compatibility with pinned model-specific runtimes.

Keep experimental dependencies isolated from production where possible.

Do not initiate unrelated infrastructure redesigns.

## 17. Research checkpoints

Complete work continuously in the following order.

### Checkpoint 1 — Research preparation

- Verify baseline metrics.
- Pin dataset and repository snapshots.
- Establish chronological evaluation methodology.
- Define challenger qualification criteria.
- Inventory verified features.
- Confirm historical preservation safeguards.

### Checkpoint 2 — NHL

- Investigate current weaknesses.
- Develop multiple challenger families.
- Conduct feature ablations.
- Test missing-data robustness.
- Evaluate probability calibration.
- Identify qualifying candidates.

### Checkpoint 3 — NBA and CBB

- Investigate existing challengers.
- Develop targeted improvements.
- Evaluate injury and lineup adjustments.
- Validate paired improvements.
- Identify qualifying candidates.

### Checkpoint 4 — NFL and CFB

- Conduct feature ablations.
- Develop targeted challengers.
- Evaluate quarterback and team-efficiency improvements.
- Investigate separate CFB postseason feasibility.
- Identify qualifying candidates.

### Checkpoint 5 — Confidence and pregame revisions

- Evaluate calibration across all five sports.
- Test alternative revision strategies.
- Analyze confidence reliability.
- Compare raw and calibrated probabilities.

### Checkpoint 6 — Final validation and handoff

- Evaluate selected candidates on untouched holdouts.
- Perform statistical comparisons.
- Freeze qualifying research artifacts.
- Prepare proposed shadow-mode configurations.
- Run appropriate regression tests.
- Verify preservation across all affected branches.
- Produce consolidated reports.

Do not stop between checkpoints unless a genuine blocker prevents all remaining work.

Continue independent research when individual tasks are blocked.

## 18. Deliverables

Create:

`reports/bp_sports_2_0_phase2/`

Include:

- `EXECUTIVE_SUMMARY.md`
- `BASELINE_COMPARISON.md`
- `RESEARCH_METHODOLOGY.md`
- `FEATURE_INVENTORY.md`
- `NHL_RESEARCH.md`
- `NBA_RESEARCH.md`
- `CFB_RESEARCH.md`
- `NFL_RESEARCH.md`
- `CBB_RESEARCH.md`
- `CONFIDENCE_CALIBRATION.md`
- `PREGAME_REVISION_ANALYSIS.md`
- `EXPERIMENT_REGISTRY.md`
- `CHALLENGER_SELECTION.md`
- `PROSPECTIVE_VALIDATION_PLAN.md`
- `PRESERVATION_VERIFICATION.md`
- `TEST_RESULTS.md`
- `REMAINING_LIMITATIONS.md`
- `PHASE_3_HANDOFF.md`

Also create machine-readable CSV or JSON outputs for:

- Model comparisons
- Paired evaluation results
- Calibration buckets
- Feature ablations
- Experiment configurations
- Statistical uncertainty
- Prediction coverage
- Artifact manifests

Store all published experiments in unique versioned output paths.

Create a ZIP archive of the final Phase 2 research reports and summarized supporting evidence so I can share them with ChatGPT for independent review.

Exclude secrets, unnecessary large datasets, and unrelated artifacts.

## 19. Final response

Provide a consolidated report directly in the Codex conversation.

Include a comparison table with:

- Sport
- Current frozen model
- Original prospective accuracy
- Challenger identifier
- Comparable baseline backtest accuracy
- Challenger holdout accuracy
- Paired improvement
- Brier score
- Log loss
- Sample size
- Coverage
- Statistical uncertainty
- Qualification status

Clearly distinguish historical backtest metrics from prospective results.

Also explain:

1. Which models improved and which did not.
2. Which new features added measurable predictive value.
3. Which experiments failed and why.
4. Whether NHL confidence behavior improved.
5. Whether pregame revision strategies demonstrated measurable value.
6. Whether existing NBA and CBB challengers remain competitive.
7. Which candidates qualify for prospective shadow testing.
8. What additional data is needed.
9. What could not be verified.
10. Whether historical preservation checks passed.
11. The recommended next steps for each sport.
12. Branch, commit, artifact and pull request references.

Do not merge research candidates into production, activate new shadow workflows, or begin Phase 3 without my approval.

Our goal is to make B.P. Sports a genuinely intelligent, statistically credible, and scalable sports prediction platform.

Accuracy targets are aspirational. Do not compromise scientific integrity to achieve them.

Begin implementation and research immediately. Do not simply return another proposed plan.