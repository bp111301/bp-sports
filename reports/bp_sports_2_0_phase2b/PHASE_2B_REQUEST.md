# B.P. Sports 2.0 — Phase 2B: Advanced Data Acquisition and Feature Engineering

Repository: `bp111301/bp-sports`

Phase 1 stabilization is complete, deployed, and verified. Phase 2A completed its initial model research across all five sports, but no new challenger qualified for production or shadow activation.

We are now beginning Phase 2B, focused on acquiring substantially better data, improving feature engineering, expanding reliable historical datasets, and resolving the underlying limitations preventing model improvement.

Act as a senior sports data engineer, quantitative researcher, machine learning engineer, and data infrastructure architect.

The objective is to improve the information available to our prediction models, not simply increase the number of features.

## 1. Review existing research

Review:

- Phase 1 deployment report
- Phase 2A executive summary
- Phase 2A feature inventory
- Phase 2A experiment registry
- Phase 2A remaining limitations
- Individual sport research reports
- Prospective validation plan
- Existing model specifications
- Existing data acquisition pipelines
- Existing source receipts and feature manifests
- Existing historical datasets
- Existing identity validation and prediction revision infrastructure

Phase 2A research branch:

`research/bp-sports-2-phase2`

Do not repeat previously unsuccessful model experiments.

Identify precisely which data limitations prevented stronger model development.

Create a new isolated research branch for Phase 2B.

## 2. Non-negotiable safeguards

- Preserve all frozen production models and weights.
- Preserve all historical forecasts and evaluations.
- Preserve all Phase 2A experiment artifacts, including unsuccessful results.
- Do not introduce data leakage.
- Do not fabricate missing historical inputs.
- Do not invent historical publication timestamps.
- Do not use final game statistics as pregame inputs.
- Do not treat current retrospective provider data as proof of historical availability.
- Do not guess team or player identities.
- Do not bypass Phase 1 data integrity safeguards.
- Do not modify production prediction behavior.
- Do not activate experimental production workflows.
- Do not purchase API s, subscriptions, or cloud resources without approval.
- Respect provider terms of service, licensing, access restrictions, and rate limits.
- Do not bypass authentication, access controls, or provider restrictions.
- Do not merge into production without approval.

All new data acquisition and feature construction must be reproducible, traceable, and independently testable.

## 3. Usage efficiency and continuity

Work continuously through the checkpoints without stopping after each sport.

Because Codex usage is limited:

- Reuse existing validated data where appropriate.
- Cache acquired datasets.
- Avoid repeated downloads.
- Avoid repeated full-repository scans.
- Test small source samples before performing large acquisitions.
- Parallelize independent sport-specific work where practical.
- Use resumable downloads and incremental processing.
- Avoid unnecessarily expensive computation.
- Stop pursuing sources that are clearly unreliable or inaccessible.
- Continue independent tasks when individual sources are blocked.

Create:

`reports/bp_sports_2_0_implementation/PHASE_2B_PROGRESS.md`

Update it after every meaningful checkpoint with:

- Completed work
- Sources investigated
- Sources accepted or rejected
- Data acquired
- Feature pipelines implemented
- Tests performed
- Artifact locations
- Commit references
- Remaining tasks
- Blockers
- Exact resume instructions

The next Codex session must be able to resume without repeating completed work.

## 4. Research and evaluate sports data providers

Actively investigate available public, free, open-source, academic, and official sports data sources.

Do not simply produce a list of potential providers. Where access is permitted, acquire sample data, inspect schemas, test historical coverage, and evaluate practical integration.

Potential sources to investigate include:

### NHL

- Official NHL statistics and play-by-play feeds
- Money Puck
- Natural Stat Trick
- Hockey Reference
- Open-source hockey analytics datasets
- Historical goalie and lineup archives
- Other reputable expected-goals and shot-quality datasets

### NFL

- nflverse
- nflfast R
- Official NFL data sources
- Pro Football Reference
- Public player participation datasets
- Public injury report archives
- Historical weather datasets
- Open-source football analytics projects

### CFB

- College Football Data
- cfbfast R
- Official NCAA and conference sources
- Public college football play-by-play datasets
- Quarterback statistics and participation records
- Historical recruiting and roster datasets
- Historical transfer and postseason availability records

### NBA

- Official NBA statistics and injury reports
- NBA Stats
- Basketball Reference
- PBP Stats
- Public play-by-play datasets
- Historical rotation and lineup datasets
- Public player impact statistics
- Archived injury and availability reports

### CBB

- Bart Torvik
- Official NCAA sources
- College basketball play-by-play datasets
- Sports Reference
- Public opponent-adjusted efficiency datasets
- Historical roster and player participation records
- Neutral-site and tournament datasets

These are investigation candidates, not preapproved or guaranteed accessible providers.

Verify current availability, access requirements, historical coverage, licensing, and technical reliability before integrating them.

Discover additional suitable sources rather than restricting research to this list.

For every provider, document:

- Provider name
- Official URL
- Supported sports
- Available features
- Historical date coverage
- Data format
- Access requirements
- Free versus paid availability
- Licensing and redistribution restrictions
- Rate limits
- Update frequency
- Publication timestamp availability
- Historical revision behavior
- Identity mapping requirements
- Reliability
- Integration complexity
- Suitability for live inference

Classify each provider as:

- Accepted
- Accepted with limitations
- Research only
- Requires approval or paid access
- Rejected
- Unavailable

Prioritize reliable sources that can support both historical research and future live predictions.

## 5. P 0 — NHL advanced data acquisition

NHL remains the highest priority.

Original prospective model:

- Accuracy: 58.76%
- Brier score: 0.2729
- Log loss: 0.9404

Phase 2A representative challenger:

- Historical diagnostic accuracy: 54.42%
- Brier score: 0.2504
- Log loss: 0.6943

These results use different cohorts and must not be interpreted as a direct paired improvement.

The underlying NHL probability problem remains unresolved.

### Acquire and validate advanced team statistics

Investigate and acquire where legitimately available:

- Expected goals for
- Expected goals against
- Five-on-five expected goal differential
- Expected goals percentage
- Corsi for and against
- Fenwick for and against
- High-danger scoring chances
- Shot location
- Shot quality
- Rebound opportunities
- Rush opportunities
- Expected shooting percentage
- Actual shooting percentage
- Save percentage
- PDO
- Power-play expected goals
- Penalty-kill expected goals
- Special-teams efficiency
- Penalties drawn and taken
- Opponent-adjusted team performance
- Score-state-adjusted statistics

Investigate whether historical event-level data can support reliable independent feature construction.

If using third-party expected-goals estimates, document the model version and whether the estimates may have been generated using a model trained on later seasons.

Distinguish retrospectively reconstructed expected-goals data from demonstrably point-in-time estimates.

### Goalie data

Acquire or construct:

- Goalie save percentage
- Five-on-five save percentage
- High-danger save percentage
- Expected goals against
- Goals saved above expected
- Recent workload
- Rest days
- Recent performance
- Historical starts
- Backup goalie performance
- Projected starter information
- Confirmed starter information
- Starter announcement timestamps

Distinguish three separate prediction scenarios:

1. Starting goalie unknown.
2. Starting goalie projected using information available at prediction time.
3. Starting goalie confirmed by an appropriately timestamped source.

Do not use actual starting goalies from completed-game box scores to simulate earlier confirmed-goalie predictions.

### Schedule and fatigue features

Construct:

- Rest days
- Back-to-back games
- Three games in four nights
- Four games in six nights
- Travel distance
- Time-zone changes
- Road-trip length
- Home-stand length
- Opponent rest advantage

Derive these using only information available before the relevant game.

### NHL acceptance criteria

- Acquire at least one validated additional NHL feature family if a suitable source exists.
- Establish a reproducible historical acquisition pipeline.
- Produce season-by-season coverage reports.
- Verify team and goalie identity mappings.
- Document feature publication assumptions and evidence.
- Demonstrate safe handling of missing special-teams statistics.
- Establish an equivalent live acquisition path or classify the feature as research-only.
- Identify which newly acquired features are suitable for Phase 2C.

If a source cannot satisfy these requirements, explain why rather than silently accepting it.

## 6. NBA player availability and impact data

Phase 2A found insufficient evidence that the existing injury adjustment improves predictions.

The existing availability comparison produced 165 wins on both sides across 256 paired games.

We need substantially better information about individual players and how their availability affects team performance.

Investigate and acquire:

- Historical injury reports
- Injury status transitions
- Report publication timestamps
- Player availability
- Starting lineup announcements
- Historical rotations
- Minutes played
- Expected minutes
- Usage rate
- Player efficiency
- Offensive and defensive impact
- On/off-court statistics
- Replacement-player performance
- Lineup combinations
- Team performance without specific players
- Historical roster changes

### Player availability framework

Develop a point-in-time framework distinguishing:

- Available
- Probable
- Questionable
- Doubtful
- Out
- Unknown

Do not assume injury statuses translate to fixed availability probabilities without empirical validation.

Investigate whether historical status transitions can support calibrated availability estimates.

### Replacement-player framework

Determine whether existing data supports estimating:

- Expected minutes lost
- Minutes redistributed to replacement players
- Replacement-player quality
- Team offensive impact
- Team defensive impact
- Positional and rotation changes

Prevent double-counting injuries already reflected in recent team performance.

Historical actual minutes may be used to construct past player profiles, but future actual minutes must never become pregame features.

Create separate early-day and late-pregame availability datasets where timestamp coverage permits.

### NBA acceptance criteria

- Establish validated player identity mapping.
- Quantify historical availability coverage.
- Identify reliable pregame publication timestamps.
- Produce reproducible player-level historical feature tables.
- Determine which availability and impact features can be used safely.
- Document missing historical evidence.

## 7. College football advanced data

Phase 2A found a modest quarterback-history and calibration signal, but the improvement remains statistically inconclusive.

Investigate:

- Quarterback EPA
- Quarterback success rate
- Passing efficiency
- Rushing contribution
- Pressure performance
- Sack avoidance
- Completion percentage over expectation where available
- Returning quarterback status
- Quarterback starting experience
- Confirmed quarterback availability
- Offensive line performance
- Defensive pressure rates
- Explosive-play prevention
- Opponent-adjusted efficiency
- Conference strength
- Returning production
- Roster continuity
- Recruiting information
- Transfer portal movement
- Coaching changes
- Special teams
- Weather

### Identity integrity

Investigate the unresolved Indiana/UCLA feature ownership issue using authoritative source evidence.

Do not assume a corrected orientation or flip signs without verification.

Implement additional checks for:

- Canonical team identifiers
- Team name changes and aliases
- Conference changes
- Home/away orientation
- Neutral-site games
- FBS/FCS classification
- Schedule identity consistency

### Separate postseason feasibility

Investigate historical:

- Bowl game schedules
- Neutral-site locations
- Coaching departures
- Transfer portal departures
- NFL draft opt-outs
- Quarterback availability
- Roster changes
- Returning production

Determine whether verified pregame roster information is sufficient to justify a separate postseason research dataset.

Do not expand the scope of frozen CFB V 1.

If reliable historical postseason information cannot be acquired, keep bowl predictions unsupported.

## 8. NFL advanced feature data

The existing NFL V 4 model remains our strongest relative performer against its home-team baseline.

Do not replace a successful foundation with unnecessary complexity.

Investigate and acquire:

- Advanced play-by-play statistics
- Offensive and defensive EPA
- Early-down success rates
- Explosive-play rates
- Quarterback EPA
- Quarterback pressure performance
- Completion percentage over expectation
- Offensive line continuity
- Offensive line injuries
- Pass protection
- Run blocking
- Defensive pressure rates
- Pass rush efficiency
- Special-teams performance
- Historical injury reports
- Player participation
- Snap counts
- Weather
- Rest
- Travel
- International game locations
- Divisional performance

### Quarterback and offensive line data

Prioritize separate validated feature families for:

- Quarterback quality
- Quarterback availability
- Backup quarterback quality
- Offensive line availability
- Offensive line continuity
- Opponent pass rush strength

Determine whether sufficient independent historical data exists to test these hypotheses in Phase 2C.

Do not rely on the extremely small Phase 2A verified diagnostic cohort for meaningful model selection.

### Weather data

Investigate historical:

- Temperature
- Wind speed
- Precipitation
- Stadium type
- Retractable roof status

Distinguish archived pregame weather forecasts from actual weather observations recorded after kickoff.

Actual game-time weather must not be presented as a historically available forecast without appropriate evidence.

## 9. College basketball advanced data

The existing CBB challenger remains competitive.

Phase 2A strict paired results:

- Existing challenger: 74.60%
- Paired control: 74.18%
- Sample: 1,890 games
- Challenger Brier: 0.16218
- Control Brier: 0.16924

However, the accuracy improvement remains inconclusive and neutral-site performance regressed.

Prioritize better information concerning:

- Opponent-adjusted offensive efficiency
- Opponent-adjusted defensive efficiency
- Pace
- Effective field goal percentage
- Turnover rates
- Offensive rebounding
- Defensive rebounding
- Free throw rates
- Strength of schedule
- Conference strength
- Neutral-site performance
- Travel
- Rest
- Tournament performance
- Returning minutes
- Returning scoring production
- Roster continuity
- Transfer portal additions
- Player experience
- Starting lineup continuity
- Player availability
- Early-season uncertainty

### Neutral-site investigation

Develop a validated venue classification system distinguishing:

- True home
- True away
- True neutral
- Semi-home or geographic advantage, where defensibly measurable
- Unknown venue classification

Investigate whether neutral-site games currently receive inappropriate home-court advantages.

Use authoritative venue and schedule information rather than relying solely on provider display labels.

Review the previously unresolved CBB opponent and orientation incidents.

Do not automatically clear quarantined cases without sufficient evidence.

### CBB acceptance criteria

- Construct reliable neutral-site features.
- Quantify neutral-site historical coverage.
- Identify usable roster-continuity features.
- Establish reproducible opponent-adjusted efficiency data.
- Preserve existing challenger records.
- Identify targeted hypotheses for Phase 2C rather than conducting broad unnecessary refits.

## 10. Point-in-time data architecture

This is one of the most important deliverables.

Develop a shared research data contract that records:

- Source identifier
- Source URL or acquisition reference
- Canonical entity identifier
- Raw provider identifier
- Feature identifier
- Feature value
- Event time
- Effective time
- Publication time
- First observed time
- Acquisition time
- Revision time
- Source version
- Data quality status
- Identity validation status
- Missingness reason
- Raw payload hash
- Transformation version

Keep these timestamps distinct.

Do not automatically treat acquisition time, event time, or effective time as publication time.

For every feature used in a historical prediction, establish why that feature was available or reasonably reconstructable at the prediction cutoff.

Implement as-of joins that prevent future information from entering earlier forecasts.

Where historical publication clocks are unavailable, classify the data explicitly as retrospective or reconstructed.

Maintain separate categories for:

- Verified point-in-time data
- Conservatively reconstructed historical data
- Research-only retrospective data
- Unverified data
- Invalid or quarantined data

Document which categories are eligible for different research and evaluation purposes.

## 11. Immutable raw data and feature storage

Design a sustainable research data architecture.

Use separate layers for:

### Raw layer

Original permitted provider payloads, metadata, acquisition receipts and source hashes.

### Validated layer

Normalized entities, canonical identities, verified records, and explicit validation results.

### Feature layer

Versioned pregame feature tables constructed from eligible inputs.

### Research layer

Frozen training datasets, evaluation cohorts, manifests, and experiment artifacts.

Consider appropriate storage technologies such as:

- Parquet
- Duck DB
- SQLite
- Compressed CSV
- JSON manifests

Select the simplest reliable approach compatible with existing architecture and local resources.

Do not unnecessarily introduce databases or infrastructure requiring paid hosting.

Do not commit large raw datasets directly into the existing Git Hub repository.

Respect source redistribution restrictions.

Store permitted large research datasets locally or in an appropriate approved storage location.

Commit reproducible acquisition code, schemas, manifests, and compact evidence where appropriate.

Include incremental updates and resumable processing.

## 12. Feature engineering framework

Build reusable feature construction modules across the five sports where appropriate.

Investigate:

- Rolling averages
- Exponentially weighted averages
- Season-to-date performance
- Recent form
- Opponent-adjusted performance
- Strength of schedule
- Home and away splits
- Rest advantages
- Travel fatigue
- Regression toward league averages
- Early-season sample uncertainty
- Player availability
- Roster continuity
- Matchup-specific advantages
- Team efficiency differentials

All rolling features must exclude the target game and all future games.

All league averages, normalization parameters, rating updates, and opponent adjustments must be point-in-time appropriate.

Test whether feature construction behaves correctly when:

- Games are postponed.
- Games are rescheduled.
- Team identities change.
- Opponents change.
- Source data is missing.
- Provider corrections arrive.
- Seasons change.
- New teams appear.
- Neutral-site games occur.
- Historical records are incomplete.

Missingness must remain explicit.

Do not silently convert unavailable statistics to zero.

## 13. Data quality and coverage analysis

For every sport and accepted feature family, calculate:

- Number of historical games
- Number of seasons covered
- Number of teams covered
- Number of eligible games
- Number of usable feature rows
- Missingness percentage
- Invalid identity rate
- Duplicate record rate
- Timestamp completeness
- Source freshness
- Historical revision frequency where observable
- Feature distribution
- Outlier frequency
- Live availability

Produce coverage reports by:

- Season
- Team
- Month
- Venue classification
- Game type
- Prediction cutoff

Investigate whether missing data is systematically associated with certain teams, conferences, game types, or seasons.

Do not create artificially favorable datasets by excluding difficult games without reporting those exclusions.

Distinguish source coverage from model prediction coverage.

## 14. Limited feature feasibility diagnostics

Phase 2B is a data engineering phase, not another unrestricted model tournament.

However, perform inexpensive diagnostic studies where appropriate to determine whether newly acquired information is worth carrying into Phase 2C.

Examples:

- Feature availability checks
- Distribution analysis
- Correlation and redundancy analysis
- Missingness sensitivity
- Simple baseline feasibility
- Targeted chronological feature ablations on declared development data
- Source consistency checks

Do not reopen or tune against previously exposed final diagnostic periods.

Do not consume an untouched final holdout merely to test whether a new feature looks promising.

Clearly identify all diagnostic datasets as development data.

Do not claim a feature improves prospective accuracy based on correlations or exploratory results.

If Phase 2B produces useful new data, prepare it for formal evaluation in Phase 2C.

## 15. Future prospective data capture

One of our biggest constraints is the lack of historically verified publication and arrival timestamps.

Design research-only capture mechanisms for:

- NHL goalie projections and confirmations
- NBA injury status transitions
- NBA lineup announcements
- NFL injury and player availability updates
- CFB quarterback and roster availability
- CBB venue and roster updates
- Advanced team-statistics publication
- Feature freshness
- Source revisions
- First-seen timestamps

Future capture should preserve immutable observations rather than repeatedly overwriting the latest state.

For every observation, record:

- What changed
- When it was first observed
- Source
- Raw payload hash
- Relevant entity identifiers
- Event identifier
- Previous observed value
- New observed value

Design efficient deduplication and semantic persistence so that unchanged polling does not recreate the commit-churn issue fixed in Phase 1.

Prepare proposed schedules, resource estimates, and isolated shadow-data paths.

Keep this proposal separate from challenger prediction activation.

Do not activate scheduled capture workflows or modify production workflows without approval.

Local, explicitly permitted research acquisition is authorized.

## 16. Data acceptance and readiness gates

A feature family should qualify for Phase 2C only when its eligibility is clearly established.

Evaluate:

- Source reliability
- Correct identity mapping
- Historical coverage
- Timestamp integrity
- Reproducibility
- Missingness handling
- Feature construction correctness
- Availability during actual inference
- Computational cost
- Licensing and permitted usage
- Data leakage risk

Classify each feature family:

A. Ready for formal challenger research.

B. Ready for limited research with explicit constraints.

C. Requires future prospective data capture.

D. Requires owner approval or paid access.

E. Rejected due to insufficient reliability or leakage risk.

Do not classify a feature as ready simply because data can be downloaded.

## 17. Testing and historical preservation

Run relevant regression tests and add tests for:

- As-of joins
- Future-data leakage prevention
- Timestamp interpretation
- Missing feature values
- Duplicate observations
- Canonical entity mapping
- Team orientation
- Player identity mapping
- Rolling feature cutoff correctness
- Neutral-site classification
- Source correction handling
- Raw payload hashing
- Dataset reproducibility
- Incremental acquisition
- Provider rate-limit handling
- Interrupted download recovery
- Historical artifact preservation

Use small deterministic fixtures where possible.

Phase 2A baseline:

- 388 passing main tests
- 46 passing legacy research tests
- 325 preserved frozen artifact entries
- 25 protected ledger paths

Verify that all existing protected records remain intact.

Legitimate production appends from existing workflows are permitted and must be distinguished from historical modifications.

Do not alter production dependencies unnecessarily.

## 18. Implementation checkpoints

### Checkpoint 1 — Source discovery and evaluation

- Review Phase 2A limitations.
- Inventory existing datasets.
- Identify additional providers.
- Test source access and sample schemas.
- Establish acceptance criteria.

### Checkpoint 2 — NHL data acquisition

- Acquire validated advanced team statistics.
- Investigate goalie data.
- Build point-in-time feature pipelines.
- Evaluate historical coverage and missingness.
- Establish live-data feasibility.

### Checkpoint 3 — NBA and CBB data acquisition

- Investigate player availability and impact.
- Acquire usable basketball feature data.
- Improve neutral-site classification.
- Evaluate roster and rotation information.
- Build validated historical feature tables.

### Checkpoint 4 — NFL and CFB data acquisition

- Acquire and validate advanced play-by-play features.
- Investigate quarterback and offensive line data.
- Evaluate injury and roster availability sources.
- Review team identity issues.
- Assess postseason feasibility.

### Checkpoint 5 — Shared data infrastructure

- Implement source contracts.
- Implement as-of joins.
- Implement immutable source receipts.
- Establish versioned feature tables.
- Design prospective capture mechanisms.
- Evaluate storage and resource requirements.

### Checkpoint 6 — Validation and Phase 2C handoff

- Complete data quality and coverage reports.
- Run leakage prevention and regression tests.
- Verify historical preservation.
- Identify approved research feature families.
- Produce targeted Phase 2C recommendations.
- Prepare prospective capture proposals.
- Package final evidence.

Continue automatically through all checkpoints.

When individual sources or tasks are blocked, document the blocker and continue with independent work.

Do not stop merely because a preferred provider is unavailable.

## 19. Deliverables

Create:

`reports/bp_sports_2_0_phase2b/`

Include:

- `EXECUTIVE_SUMMARY.md`
- `DATA_PROVIDER_REGISTRY.md`
- `SOURCE_ACCESS_AND_LICENSING.md`
- `NHL_DATA_ACQUISITION.md`
- `NBA_DATA_ACQUISITION.md`
- `CFB_DATA_ACQUISITION.md`
- `NFL_DATA_ACQUISITION.md`
- `CBB_DATA_ACQUISITION.md`
- `FEATURE_INVENTORY.md`
- `DATA_COVERAGE_REPORT.md`
- `DATA_QUALITY_REPORT.md`
- `POINT_IN_TIME_ARCHITECTURE.md`
- `FEATURE_ENGINEERING_REPORT.md`
- `LEAKAGE_PREVENTION_REPORT.md`
- `PROSPECTIVE_CAPTURE_PLAN.md`
- `STORAGE_AND_RESOURCE_REPORT.md`
- `FEATURE_READINESS_MATRIX.md`
- `PRESERVATION_VERIFICATION.md`
- `TEST_RESULTS.md`
- `REMAINING_LIMITATIONS.md`
- `PHASE_2C_HANDOFF.md`
- `REPRODUCE.md`

Produce machine-readable CSV or JSON evidence for:

- Provider inventory
- Source access results
- Historical coverage
- Feature missingness
- Timestamp completeness
- Identity validation
- Feature readiness
- Dataset manifests
- Data quality results
- Prospective capture requirements
- Estimated storage requirements
- Acquisition and inference feasibility

Create a shareable ZIP archive containing the final reports, compact supporting evidence, and relevant reproducibility documentation.

Exclude raw large datasets, restricted provider content, credentials, secrets, and unrelated artifacts.

## 20. Final response

Provide a consolidated report directly in the Codex conversation.

Include a comparison table for all five sports showing:

- Original available feature families
- Newly acquired feature families
- Newly validated historical games
- Historical seasons covered
- Point-in-time eligibility
- Missingness rates
- Live-data availability
- Phase 2C readiness

Also explain:

1. Which new data providers were successfully integrated.
2. Which providers failed or were unsuitable.
3. What data was actually acquired rather than merely identified.
4. Whether our historical research datasets became substantially larger or more informative.
5. Whether reliable NHL expected-goals and goalie-performance data is now available.
6. Whether NBA player availability and replacement-player research is feasible.
7. Whether NFL quarterback and offensive line research has improved data support.
8. Whether CFB quarterback and postseason research is feasible.
9. Whether CBB neutral-site and roster-continuity data improved.
10. Which feature families qualify for Phase 2C.
11. Which features require future prospective capture.
12. Whether any useful data requires a paid provider.
13. Remaining data quality and publication-timestamp limitations.
14. Historical preservation results.
15. Regression test results.
16. Branch, commit, artifact and pull request references.
17. A prioritized recommendation for Phase 2C challenger experiments.

Do not claim model accuracy improvements from data acquisition alone.

Do not conduct broad Phase 2C model training, promote challengers, activate new scheduled workflows, or merge production changes without my approval.

The objective is to give B.P. Sports substantially better information so that our next research pass has a legitimate opportunity to produce stronger models.

Begin implementation immediately. Actively acquire, validate, and engineer usable data rather than simply returning another research proposal.