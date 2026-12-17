# NBA data acquisition and player feature engineering

New acquisition, not another model tournament. Three compact public player-box archives (2023/2024/2025 season-ending labels), an ESPN full player-box summary and current 30-team catalog, the official NBA injury index and two official PDF snapshots were actually downloaded. NBAStats and PBPStats samples timed out; Basketball Reference robots restrict gamelogs/on-off/lineups, so no restricted data was requested. No access workaround, paid API, production change or schedule activation.

## What became available

| Season-ending label | New accepted player-game rows | Provider-type 2 games | Canonical teams | Players | Prior minute missingness | Raw minutes missingness |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023 | 31551 | 1230 | 30 | 548 | 5.61% | 17.92% |
| 2024 | 32528 | 1231 | 30 | 588 | 5.63% | 18.46% |
| 2025 | 32610 | 1231 | 30 | 580 | 6.06% | 19.25% |

These enrich already available team schedules with new player-level information, not new independent games/outcomes. Scope explicitly filters provider season_type2 and the authoritative 30-team catalog; all-star/nonregular rows excluded with counts. Provider type 2 has 1231 games in 2024/25, so cup-final/standings eligibility is not independently proved. Full schedule/cup classification must be joined before formal scope claims. This family is **B: limited reconstructed research**, not verified historical PIT or production-ready.

Players use exact `espn:athlete:<id>`, team/opponent IDs checked against existing authoritative team-game archive. Duplicate player-game or same-team opponents fail. One newly acquired official game summary has 30/30 matching ordered team/athlete IDs against the player archive. This is one independent crosscheck, not proof of every player in every historical season. No cross-provider/name-based identity guesses.

## Features and leakage controls

Reusable features.py constructs strictly previous-UTC-date rolling 5-game, derived from timezone-aware actual `game_date_time` rather than local `game_date`, means of minutes, points, shot attempts, free-throw attempts, turnovers and a labeled usage proxy (FGA+.44 FTA+TO, not official possession usage). Season/team changes reset history; same-day games are batched and cannot feed each other. Cold-start and absent source minutes remain null. No future actual minutes, starter flag, `active`, or target box-score value is a pregame predictor.

The local per-game feature table is retrospectively indexed by completed-game rosters. **Target membership itself is not known pregame.** For formal use, `asof_player_profile` requires an independently supplied roster identity known at cutoff; do not aggregate only actual future participants. This limitation blocks claims of a ready lineup model.

`redistribute_minutes` is an explicit conserved-minute hypothesis over prior profiles: absent validated IDs lose their prior expected share, redistributed to supplied known replacements; invalid/unknown IDs or no replacements fail. It establishes neither player-quality/offensive/defensive impact nor a calibrated injury probability. To prevent double counting, any future impact test must be a residual over a fixed same-cutoff team baseline, with equal-time injured/control cohorts and independently estimated replacement quality.

## Availability observations

Availability states are available/probable/questionable/doubtful/out/unknown, with no fixed numeric probabilities. Two official PDF s labeled 12/16/26 12:00 AM and 12:30 AM acquired and content-hashed. Provider labels, first-observed and acquisition clocks are distinct; publication is null because original first release/arrival and timezone evidence are not independently established here. Status token counts are compact evidence, not a trusted player-ID transition dataset. Report names lack stable IDs and no identity crosswalk was guessed.

Early/late **report snapshots** exist, but no trustworthy historical early-day/late-pregame player availability dataset was established. Future approved research capture needs immutable hash/first-seen, canonical game/player mapping and previous/new status; unchanged polling should deduplicate semantic states. No workflow activated.

## Provenance, quality, reproduction

Raw content and derived Parquet remain outside Git at `/workspace/bp-phase2b-data/nba`. Canonical derived versionfeatures_v4; preliminary v 1 unfiltered andv 2 scoped exploration retained locally and not canonical. No older model/research result was overwritten. Raw receipts record source URL, actual acquisition/first-seen clocks, status/hash/size, publicationnull. Dataset manifests SHA-256 sources, transformation and Parquet outputs. Team/month/season coverage and missingness are machine readable; source publication completeness 0%, game-time completeness 100% on accepted cohorts. Missingness is not equated to injury or zero minutes.

Reproduce acquisition with acquire.py (cached receipt prevents unchanged downloads), then engineer.py into a fresh version directory. Exact cache hashes must match. Existing team-box cache is read-only and used for ordered identity crosschecks. No raw redistribution permission inferred from public access or an open-source code license; licensing remains a gate before redistribution/commercial integration. NBAStats/PBPStats response failures are environment sample failures, not global provider verdicts.

Eleven deterministic tests passed: same-day/target exclusion, cold starts, duplicate/identity rejection, categorical unknown states, conserved replacement minutes/unknown identity failure aware as-of cutoff, late-local-date/future-UTC leakage rejection, absent/naive event-clock failure, same athlete-game assigned to two teams, and team/season resets. Mixed-season queries require an explicit target season. No models fitted and no accuracy improvement claimed.

Evidence: evidence/nba/provider_registry.json, access_results.json, coverage.json, coverage_team.csv, coverage_month.csv, identity_validation.json, injury_snapshots.json, dataset_manifest.json, feature_readiness.json, identity_source_manifest.json and tests_v4.txt. Phase 2C priorities: independently known roster joins, larger past-player profiles with timestamp evidence, equal-cutoff injury transition capture, empirically calibrated replacement/availability residuals. No new activation is authorized.

## Temporal correctness revalidation

Root review identified an unsafe interpretation in the preliminary pipeline: local sport `game_date` could precede a prediction's UTC day even when the actual event was later than that prediction (for example Jan 2 local/Jan 3 UTC). Canonicalv 4 uses the actual aware `game_date_time` converted to UTC, applies a full UTC day embargo, rejects missing/naive event clocks and rejects duplicate athlete+game ownership across teams. The as-of API additionally isolates the explicitly chosen season and team. All earlier local derived tables remain preserved but are superseded for eligibility. No fresh download or model fit occurred. Eleven adversarial tests pass. The target actual roster remains retrospective metadata, never pregame roster proof.
