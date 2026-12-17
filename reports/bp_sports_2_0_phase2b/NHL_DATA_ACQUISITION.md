# NHL data acquisition

## Result

A validated additional official event-data family is now available for **limited development research**. The expanded cohort covers **591 regular-season games across all 32 teams**, from 2024-10-04 UTC inclusive through 2025-01-01 UTC exclusive. It contains 1,182 team-game rows and 1,243 goalie observations for 89 canonical goalie IDs. The original Seattle pilot contains 82 games; 38 overlap the prefix, yielding **635 distinct games in the combined Phase 2B source cache**. These are newly enriched event payloads, not demonstrated net-new matchups relative to Phase 2A's 9,781 historical games.

The prefix adds complete all-team history inside its declared boundaries, replacing the pilot's sparse opponent histories. **Readiness remains B: retrospective/reconstructed development, not A: verified point-in-time data.** No model was trained and no accuracy improvement is claimed.

## Providers investigated

- **Official NHL:** public schedule, PBP and a box-score sample returned usable JSON. Canonical game/team/player/goalie IDs, shot geometry, situation codes and event clocks are available. Access is demonstrated; source redistribution rights and historical publication vintages are not established. Raw content stays outside Git.
- **Money Puck:** terms, robots and advertised CSV requests returned the same HTTP-200 data-license notice rather than data. It explicitly requests a licensing agreement for scraping. No alternate headers, mirrors, access bypass, contact or purchase was attempted. x G/GSAx were not acquired.
- **Natural Stat Trick:** robots restrict relevant game/download routes and specify a 240-second crawl delay. No restricted extraction was performed.
- **Hockey Reference:** robots restrict relevant box-score/gamelog routes. No bypass or extraction was attempted.
- **hockey R:** public Git Hub documentation, package license and repository metadata were sampled. It describes its own official-NHL-PBP-based x G model, not a Money Puck dataset mirror. The package MIT license was verified; separately hosted data/model repositories declare no license in sampled metadata. Model documentation dated 2022-09-06 loads seasons 2011:2022, so earlier-season applications would involve later training data. Current exported model vintage and data rights remain unverified. No x G data or model weights were downloaded.

Request URL s, response statuses, hashes and precise limitations appear in `evidence/nhl/access_results.json`, `provider_registry.json`, `hockeyr_probe.json` and the prefix provider entry. Public access is not treated as a blanket redistribution license.

## Acquisition, storage and reproducibility

`acquire_prefix.py` queries 13 official weekly schedule catalogs and validates the regular-season prefix before fetching PBP. It reused 38 Seattle pilot payloads and acquired 553 additional PBP payloads. Measured additional network transfer was **74,245,139 bytes**, below the authorized 120 MB bound, with one second between new requests. Access restrictions or budget exhaustion stop acquisition; successful cached payloads are reused and hash-verified. Current source code carries the cumulative bound across resumptions and retains operational attempt records.

Raw payloads, named cache copies and versioned normalized/feature CSV s remain outside Git at `/workspace/bp-phase2b-data/nhl/`. The content-addressed raw layer preserves source bytes. Canonical expanded outputs are under `prefix_2024_v1/validated_v1`; compact evidence is `evidence/nhl/prefix_2024_v1/`. All **591 PBP hashes, 13 catalog hashes and three derived CSV hashes** verified. Exact catalog target hashes and transformation hashes are retained. Reproduction refuses overwriting a published feature-output version.

The first acquisition used the original bounded client; later source refinements improve future resumption bookkeeping without changing this completed first-run cohort. No production workflow or scheduled capture was activated.

## Features and validation

The transformation checks final game state, expected game ID, ordered schedule identities, aware start clock, season/game type, duplicate roster identities and goalie roster/team/position. Coordinates outside the rink become explicit missing values without altering raw payloads. Distance uses the event's home defending side and owning team to select the **actual attacking net**; unknown orientation stays missing. A near-net share means attempts within 25 feet of that net: it is a transparent geometry proxy, **not x G or a validated high-danger scoring model**.

Shots, goals and misses provide unblocked-attempt volume. Corsi, rush/rebound classification and proprietary shot quality are not guessed. PP/PK attempt counts require known skater states and both goalies present; empty-net six-on-five and unknown states are excluded explicitly. These counts are not independently calibrated special-team efficiency or special-team x G.

Rolling means exclude the target game and the entire target UTC day; seasons reset. All 1,182 team-game rows have complete supplied history **within this prefix**, with no whole-season or January–April claim. Each team's first row lacks prior history, giving **2.7073% missingness** for rolling geometry, PP/PK attempt counts and rest. Rest is available only with independently complete supplied schedule history; sparse-history gaps remain a separate observation. These features assume a target scheduled-start development cutoff, not verified early-day publication availability. Completed-game/publication arrival clocks remain unverified.

Quality results: no duplicate team-game rows, invalid identities, invalid ownership, invalid coordinates or missing orientations were observed. There were **1,748 ineligible/unknown manpower attempts**, retained as quality counts. By-team, month and provider venue-flag coverage and distributions are included. A provider neutral-site flag is not an independently verified geographic advantage classification. Travel, road trips and time-zone fatigue were not fabricated without authoritative venue histories.

## Goalies and scenarios

`goalie_profiles.py::asof_goalie_profile` supports explicit caller-supplied unknown/projected/confirmed scenarios. Unknown stays unknown. Projected or confirmed requires an independently validated pre-cutoff announcement/projection receipt, canonical goalie/team/target identities, source hash, and aware publication/first-observed clocks. Postgame starter evidence is rejected.

The API returns prior weighted save percentage, observed workload, recent appearances and an observed gap after excluding the target game and target UTC day. Partial history cannot establish actual goalie rest. A date-only event clock is insufficient. Actual target goalie appearances must never be used to simulate earlier confirmed-start forecasts.

The pilot `goalie_v3` version retained 176 observations for 63 goalies with official event clocks. The expanded prefix supplies **1,243 observations for 89 goalies** with the same provenance semantics. Historical publication timestamps and starter announcement receipts remain unavailable. No GSAx or verified projected/confirmed starter dataset is claimed.

## Correctness history and tests

Root review identified genuine issues in the initial pilot geometry/manpower/rest implementation. Preserved V 1 source copies, flat evidence and original local CSV hashes remain available. Canonical corrected pilot outputs are `validated_v2` and `evidence/nhl/v2/`. Correct attacking-net geometry changed 105 team-game distance values; opponent rest became missing rather than a false complete-history estimate. A temporary local CSV path mistake was corrected and all original V 1 hashes restored; the reexecution annotation records it. No Phase 2A or production artifact was affected.

**22 NHL tests pass**: geometry direction and missingness, empty-net handling, identity/final-state/roster guards, target/future exclusion, season reset, partial-history rest, goalie scenario/receipt constraints, precise event clocks, prefix bounds, schedule orientation, duplicate records and raw-preserving outlier handling. Existing pilot, V 2 and goalie V 3 data remain unchanged by the expansion.

## Phase 2C handoff

Carry the new geometry, unblocked-attempt, explicit manpower and observed goalie-performance families into constrained development only. The complete three-month all-team prefix is more informative than the Seattle slice, but it is not a source-vintage proof or a broad multi-season dataset. Verified historical x G, GSAx, starter announcements and complete goalie rest still require additional legitimately licensed or independently timestamped evidence. Future prospective capture could establish first-seen values and revisions; it requires separate approval and has not been activated.
