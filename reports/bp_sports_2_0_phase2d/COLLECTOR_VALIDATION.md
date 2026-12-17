# Collector validation

Canonical source evidence is `evidence/sources/final_validation_v2.json`, with the final archive state in `statistics_recovery_v2.json`. Raw provider material remains at `/workspace/bp-phase2d-data/sources/v1`; its observation archive contains **406 rows** and 20 immutable poll receipts. All stored raw hashes passed verification. No collection or shadow workflow was activated.

## Real current acquisition

The NBA provider injury sample produced 112 exact-provider-player status observations. Two official injury PDFs were downloaded and locally extracted, yielding document-level evidence only. The NFL official report produced 278 player-path practice/game-status observations, including eight quarterbacks and 41 offensive linemen labeled T/G/C. The sample contains 107 did-not-participate, 98 limited and 73 full-practice reports. Game-status fields were seven Questionable, three Out and 268 Unknown; missing status never means healthy.

College samples added two current affiliation observations, two aggregate team-statistic observations and ten CBB event/venue observations. CFB's current-day event response was empty. All ten CBB events contain provider venue IDs, while independent true-neutral classification remains unknown. The observations are source facts, not new model predictions or qualification outcomes.

Initial acquisition safely stopped on NBA index redirects, the global NFL response exceeding 2 MB, and NWS HTTP 403. The exact same-host NBA season redirect was inspected; the later cross-host current-index route was not automatically followed. Two explicit established official PDF URLs were sampled instead. Source robots checks allowed the NFL injury and NBA static-document routes for the research user agent; broader usage rights remain unverified.

## Schema correction and preserved evidence

CFB's aggregate response repeated `receiving:receivingYards` twice with equal values of 2249.0. The first strict parser safely blocked it. The retained `adapters_v1.py` and `normalized_capture_v1.json` preserve that behavior. A separately identified college-statistics transformation collapses only exactly equal duplicates and records their count; conflicting duplicates still reject. One new CFB observation was appended from the cached payload with actual new normalization clocks. No source was downloaded again and no earlier observation was overwritten. The initial archive count of 405 is superseded by the canonical 406, not erased.

The original CBB aggregate observation replays with its original adapter snapshot; other accepted records replay with the current compatible adapters. Current aggregate-schema metadata is versioned. Final validation records the tested source hashes, dependency version, test log hash, actual observation counts, canonical database hash and replay checks.

## Immutable observations and tests

Every identical replay added zero semantic observations and left SQLite bytes unchanged. Unique poll receipts preserve actual current operational captures without Git writes. Source publication, acquisition, first-observed, revision and effective clocks are not substituted for one another. Archive locking/concurrent-writer validation is supplied by the shared Phase 2D ObservationArchive tests; this source suite exercises the same archive interface.

**Eight deterministic source tests passed** in 0.54 seconds. They cover direct ID extraction without names, conflicting identities, team conflict, duplicate player reports, unknown status without probability imputation, official HTML schema changes, player-path namespaces, unknown venue/affiliation history, equal versus conflicting statistic duplicates, null/NaN handling, document-only identity/publication limits, immutable status changes and replay deduplication.

A controlled fixture changes Questionable to Out and verifies an append-only previous-observation chain. **No actual live status transition was observed** in the bounded source sample. The two NBA document snapshots do not prove pregame player transitions or historical report arrival times. Manual CLI argument help and Python compilation passed; no synthetic test is described as live acquisition.

## Scope limits

Provider-public technical access is not a commercial license or proof of low-latency completeness. Exact game/player/team crosswalks, announcement semantics, source-freshness SLOs, durable storage/retention and unattended alerting still need review. Current aggregate statistics cannot backfill historical forecasts. CFB postseason data capture does not enable bowls. No historical quarantine was cleared, no public accuracy total includes these observations, and no hosted production verification is claimed.
