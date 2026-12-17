# CBB Phase 2B acquisition and venue engineering

## Actual acquisition and provider decisions

Acquired eight ESPN public scoreboard samples on November 24–27,2024 and November 23–26,2025, containing **500 unique game records,397 provider team IDs, two season labels 2025/2026**,8,446,956 raw bytes. These are newly acquired/validated source observations, not a claim of 500 games absent from every earlier repository archive. Mixed opponents may include non-D 1 programs; division-wide coverage is not established. Separate ESPN summaries for disputed 401920567/401929280 contain exact player IDs/box statistics, and an NCAA-derived Henry GD mirror scoreboard sample was acquired. Those are real payloads, not a provider wishlist. No final score/minute is used as a target game's pregame feature.

Bart Torvik robots 200 explicitly prohibits JSON/results/time-machine paths and GPTBot: no corresponding data endpoints pursued. Sports Reference robots 403: stopped. The NCAA mirror is not a direct NCAA integration, and its software license is not a data redistribution license. A single ESPN date-range sample 400 exposed an unsupported request format; replaced with ordinary single-date API calls. No authentication, robot restriction or rate limit was bypassed. No paid source purchased. Public endpoint access is not a redistribution license: raw content remains local, compact metadata/derived counts only are committed. Provider details/access/rate/publication/licensing references are in evidence/cbb/provider_registry.json and access_results.json.

## Reproducible local layers

Manual source acquisition: research/phase2b_20261216/cbb/acquire.py, cached content SHA-256 plus first acquisition receipt outside Git in /workspace/bp-phase2b-data/cbb. Repeated URL acquisition reuses its retained receipt/raw hash rather than downloading unchanged data. Source publication remains null; ETag/Last-Modified are metadata, never silently promoted to publication proof. No scheduled workflow activated. A complete robust range-download client is not claimed; sources were bounded small daily JSON responses, with interruption producing no completed receipt. Shared root acquisition framework provides broader resumption/retry contracts.

Build: `/tmp/bp-audit-venv/bin/python research/phase2b_20261216/cbb/build.py`. Exact source hashes verified before normalization; duplicate game IDs counted. Local validated_v1.parquet, features_v1.parquet, postgame_player_profiles_sample.parquet have SHA-256/size manifests in evidence/cbb/dataset_manifest.json. These local derivatives are rebuildable and not immutable raw observations. Large/restricted sources are not committed.

Normalized event IDs and ordered home/away team IDs are exact provider IDs, never guessed from names. Same-team/missing orientation rejects. Provider ID identity checks pass 500 rows; this does not assert independent NCAA entity mapping or historic alias ownership. Season labels are derived using July boundary for basketball season-end year, not a conference-membership assertion. Source event dates complete 100%; source publication completeness 0%; venue IDs complete 100%; independently verified historical venue-affiliation completeness 0%. Source coverage by season/team/month/reportedneutral/conference is in coverage_dimensions.json; this sample is not complete historical schedule coverage or model prediction coverage.

## Venue and neutral-site findings

The classifier distinguishes verified true_home, true_away, true_neutral and unknown. It requires an explicit independent-affiliation verification flag; default false means **all 500 strict venue classes remain unknown**. Reported neutral flags, event venue IDs and team arena IDs are retained as separate evidence. A neutral flag at a reported team home arena is a contradiction requiring review, not a forced neutral designation. Shared venues/geographic advantage remain unknown; no fabricated semi-home distance or historical team arena tenure.

Read-only frozen paired-ledger diagnostic:312 provider-reported neutral rows among 1938 pairs; **zero have a nonzero stored home_advantage**, with zero missing home_advantage fields. Thus no evidence supports blaming the prior neutral-site regression on that particular coefficient being left on. This is not an audit of every coefficient or proof that every neutral flag is authoritative. Independent venue affiliation/event-host sources remain necessary for reliable true-neutral training labels.

Current ESPN summaries for 401920567 and 401929280 were hashed and compared with saved ordered IDs, but remain **unresolved**: a current schedule/box cannot prove the original forecast's feature ownership/publication vintage. See incidents.json. No quarantine was cleared and no original forecast/evaluation modified.

## Features, roster and missingness

Implemented strict earlier-UTC-day, same-season observed-history team scoring means and history counts. Current/future games never influence their own features; season reset is explicit. **123/500 rows** have earlier sampled history for both teams. This is sample-history coverage, not complete season-to-date efficiency. No opponent-adjusted rating is claimed from incomplete opponent histories. Same-day history is embargoed; missing history stays null.

Incomplete daily sampling cannot establish exact rest: rest_days stays null. observed_gap_days records the gap between observed source games only and must not be called actual rest or used as a verified rest feature. Travel/venue coordinates and complete schedule are missing.

Box samples provide provider athlete IDs and historical actual minutes for postgame profile use only. No pregame roster/starting lineup or publication transitions were established. Implemented a missingness-explicit player continuity function, but **no qualified roster-continuity dataset** is claimed from two incident samples. Futureactual minutes never become expectedminutes. No new models or outcome-based feature selection were performed.

## Readiness and next experiment constraints

- **B:** venue-ID consistency/provider-neutral evidence and earlier observed-game scoring/history diagnostics, explicitly retrospective/incomplete and without independent historical publication vintages.
- **C:** authoritative venue affiliation/true-neutral/semi-home classification; complete schedule rest/travel; timestamped roster/lineup continuity; opponent-adjusted efficiency needs complete earlier opponent history.
- Bart Torvik restricted access is rejected for this automated acquisition; an expressly permitted licensed delivery would require owner/provider authorization. Sports Reference unavailable. No useful data is asserted to require a purchase yet; legitimate alternatives remain under investigation.

Phase 2C priority: independently validate neutral/arena affiliations and collect complete earlier schedules, then test venue interactions against the existing paired control while preserving its currently correct neutral home-advantage zero. Build complete player-season participation/vintage data before roster-continuity refits. No claims of improved model accuracy from these acquisitions.

## Tests and preservation

Six deterministic tests pass: contradictory/unverified neutral classifications; same-day/current/future/season-boundary leakage prevention and unknown exact rest; timezone and unavailable roster handling. New paths only; production, original historical records, frozen bundles and all Phase 2A artifacts remain untouched. Raw payloads and derived tables stay outside Git. Source availability is presently demonstrated by permitted manual requests only; production reliability/terms and scheduling require separate approval.

## Correctness revalidation

Added duplicate/missing/ordered row identity rejection, event-vs-competition ID/date conflict detection and nested competitor-vs-team ID checks. Duplicate source observations now require explicit revision resolution, not silent last-row selection. Venue classification requires explicit boolean neutral state plus independently verified affiliation and nonempty source URI/hex SHA-256 evidence; a caller boolean alone cannot establish true home/neutral. Revalidated all 500 cached records with zero new rejections; feature tables are identical to retainedv 1 and no local table was overwritten. No source requests repeated. Evidence: correctness_revalidation.json; six guards passed.

## Full-season archive extension — new dataset v 2

Existing `research/cbb/develop.py` supplied the precise Sports Dataverse ESPN team-box release family. Git Hub release metadata 200 confirmed `team_box_2024.parquet`,975571 bytes; repository license endpoint 200 identifies CC-BY 4.0. Downloaded and hashed that exact public asset once, leaving original 500-game sample and manifests unchanged. No raw archive committed; inherited ESPN redistribution rights are not independently established.

New archive contains **6240 games /12480 team-game rows /717 providerteam IDs**, season-end 2024,2023-11-06–2024-04-09 UTC. Both-side IDs/opponent IDs and mirrored scores validate for all 6240 pairs; no duplicate team-game rows.717 IDs include low-coverage/lower-division opponents; this is not a verified complete D 1-only schedule. Combined with earlier 500 samples these are 6740 nonoverlapping acquired event observations across three season labels, only one full-season archive. Novelty versus all earlier repository caches is not asserted.

`fullseason.py` builds new local `fullseason_v2/team_boxes_validated.parquet` and `prior_efficiency.parquet`. Estimated possessions=FGA−OREB+TOV+.475 FTA, with nonpositive/nonfinite/missing denominators excluded explicitly. Prior offensive/defensive efficiency is 100×earlier points/earlier estimated possessions, strictly earlier UTC dates and same season, never targetboxscore as a feature.11762/12480 team-game rows have usable prior efficiency; **5.7532% missingness** remains explicit. These are unadjusted estimates, not validated possession counts or opponent-adjusted ratings. Exact schedule rest and complete opponent histories remain unverified. Event clocks 100% aware; historical publication/arrival completeness 0%, so **B limited reconstructed development research**, no historical PIT or model accuracy claim. This substantially improves available inspectable team-stat detail beyond the eight-day sample; it does not solve roster timing.

Player archive integration remains incomplete: one hoop R repository Rsource listing was inspected, but the initial filename filter did not discover a player loader. No guessed download endpoints or claim that no such archive exists. Two incident box samples still do not establish longitudinal player continuity or pregame returning-roster coverage. Future investigation should locate documented player release loaders and validate source IDs/times rather than force guessed names.

Archive discovery/licensing metadata and exact source receipt are recorded in archive_discovery.json/fullseason_v2_summary.json; local derivative hashes/sizes in fullseason_v2_manifest.json. Eight deterministic tests now pass, including missing-denominator, same-day/current-game efficiency leakage and malformed identity/time/duplicate guards. No model was trained; the previously exposed Phase 2A diagnostic outcomes were not reopened for feature selection.

## Final pair-integrity guards

Full-season construction now rejects known reciprocal-opponent, score, aware-clock, season and home/away conflicts **before feature construction or output publication**, rather than merely logging them after writes. Negative/nonfinite source counts or nonpositive possession denominators stay unknown; missing score numerators cannot contaminate rolling efficiency. Ten adversarial tests pass. Revalidated all 12480 cached rows/6240 games; the features remain identical to retainedv 2, with no tables rewritten. Source hash and validation receipt are in final_guard_revalidation.json.
