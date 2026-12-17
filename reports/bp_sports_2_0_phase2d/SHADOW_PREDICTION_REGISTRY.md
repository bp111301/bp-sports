# Isolated shadow prediction registry

The implementation in `research/phase2d_20261217/registry.py` provides a local append-only SQLite registry for future isolated research. It **does not activate a shadow candidate**, write public predictions, or contribute to public accuracy totals. All new cohorts must explicitly carry `activation_approved: false`; the only supported modes are `fixture` and `operational_testing`. There is no prospective activation API. An approval decision would require a separately reviewed activation implementation and source/candidate readiness, not a caller setting a Boolean.

## Record architecture and API

`Registry(path, mode='operational_testing')` requires an external `research-shadow` or `bp-phase2d-data` storage namespace. Repository paths, sibling production checkout paths, and foreign databases are rejected. Foreign databases are probed read-only before journal-mode changes. Schema mismatches are blocked instead of silently migrated. Clock injection is permitted only in the explicit synthetic fixture mode; operational creation timestamps come from the actual UTC runtime clock.

The API is `create_cohort`, `observe_game`, `register_eligible`, `record_prediction`, `record_block`, `grade`, and read-only `export_snapshot`. Export contains separately identified cohorts, schedule observations, eligible games, predictions, blocks, and grade events. Every exported record remains labeled fixture or operational testing through its cohort/prediction classification; `activation_enabled` is false. The parent reporting interface can derive initial and closing views without mutating originals.

A prediction records canonical ordered game/team IDs, candidate/model version, model artifact hash, actual creation time, cutoff, scheduled start, raw home/away probabilities, optional separately validated calibration/hash, feature manifest hash, source observation references and clocks, validation/missingness states, predicted winner, cohort, revision number, original/previous prediction IDs and a content hash. Final results and grading timestamps are append-only grade events joined to forecasts, rather than fields overwritten into the original prediction. Unknown or invalid inputs must produce a registered block instead of a forecast.

## Temporal and identity safeguards

The registry preserves Phase 1 principles: immutable originals, parent-linked pregame revisions, exact ordered identity, final-only settlement and correction provenance. It uses a separate research database rather than importing/relabeling old public predictions as new prospective evidence.

A registered eligible game and locked cohort/model/hash are required before prediction. Probabilities must be finite, strictly between zero and one, and sum to one. Calibration needs explicit separate-validation metadata and its artifact hash. A declared fallback requires a supplied evidence reference; an unknown/missing-critical state cannot silently become a prediction.

Actual creation time is generated **after acquiring the writer transaction**. A queued writer cannot preserve an earlier timestamp to slip past a cutoff or kickoff. Source first-observed, acquisition, publication and revision clocks supplied in the manifest must not exceed actual creation; publication claims require evidence references. These are schema/ordering guards, not independent authentication of a caller's source claims. Before any activation, an adapter must resolve references against the immutable capture store and verify candidate-specific cutoff/identity eligibility. A string saying `verified` is not itself scientific proof.

Predictions must precede their cutoff and the earliest observed scheduled start. Previously observed live/final/actual-start evidence permanently prevents revisions, even if a later schedule response says pregame. A changed opponent or ordered identity conflict blocks inference; postponed/canceled current states block inference. A later postponement cannot reopen an already elapsed earlier start. This is deliberately conservative; independently verified remapping requires explicit future review rather than a guessed reconciliation.

Schedule semantic state changes append previous-observation chains. A→B→A corrections produce a new A transition; identical consecutive polling produces no new state. Block reason reversions similarly append history, while consecutive identical blocks deduplicate. Originals are unique per game/model/version, and game/model/version/cutoff combinations are unique. Revisions must append the latest same-cohort prediction and advance their cutoff.

## Final-only settlement and corrections

`grade` requires a verified final result, matching ordered identities, nonnegative integer scores, elapsed scheduled start and HTTPS source/hash provenance. Duplicate final scores return the latest grade without a new row. A changed score requires correction reason, correction evidence and new source hash; it appends a previous-grade link. A later official reversal back to an earlier score remains another correction, preserving every earlier result and forecast. Scores may tie where the sport permits; the reporting layer must disclose its tie policy rather than fabricate a winner.

Official-source and identity fields are adapter assertions validated structurally here. The registry cannot establish that an arbitrary URL/hash corresponds to authentic provider content without the capture/verification adapter. This limitation is explicit and does not confer Gate B readiness.

## Concurrent writers and immutability

Initialization uses a per-database OS file lock and singleton schema metadata. Writes use SQLite WAL, full synchronization, busy timeouts and `BEGIN IMMEDIATE`. Unique constraints and transaction-scoped latest-parent/cutoff checks prevent check-then-insert races. Database triggers reject update/delete operations on every record table and metadata. Read exports use a read-only connection and consistent transaction snapshot.

There is no Git commit/push, scheduler, public-ledger import, automatic candidate activation or promotion code. Source bodies and SQLite databases remain outside Git.

## Verification and evidence

Deterministic tests exercise concurrent **first initialization**, concurrent original writes, immutable originals and parent-linked revisions, held-writer cutoff expiry, kickoff/actual-start blocking, changed opponents, postponement, schedule/block reversions, source-clock integrity, probability/model validation, final-only grading, duplicate settlement, official corrections and foreign-database preservation. Exact final counts and source hashes are in `evidence/registry/test_results_v1.json`.

`fixture_snapshot_v1.json` and `fixture_smoke_v1.json` are explicitly synthetic integration evidence. The external fixture database is `/workspace/bp-phase2d-data/registry/fixture_v1/shadow.sqlite`. It contains two inactive synthetic cohorts, eight eligible cohort-game records, nine initial/closing prediction rows, one block and four grading events including a score correction. Candidate fixture coverage is 2/4; control fixture coverage is 3/4. One additional candidate game is blocked and another is missing, so neither disappears from denominators. Three final games and the correction support reporting verification. No actual future game prediction, qualifying cohort, live grading or production settlement is claimed.

## Capture-store binding integration

The separate `binding.py` resolver now reads the actual capture database in read-only mode, verifies observation content IDs, raw payload SHA-256, normalization receipts, declared source/entity/feature/event requirements, and formal knowledge-clock eligibility. `record_prediction_from_archive` fills references from that resolver rather than accepting self-attested references. Four tests cover this source-to-registry path, wrong-game/cutoff rejection and corrupt evidence. Two real current NBA/NFL receipt bindings passed without writing predictions; evidence is `evidence/binding/real_receipt_binding_v1.json`.

This establishes local provenance consistency, not remote truth, cross-provider identity, source rights or target-game availability. A future approved writer must use the trusted resolver and model-specific feature contract; the low-level registry alone does not authenticate arbitrary caller claims. All cohort activation guards remain unchanged.
