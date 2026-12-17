# Prospective data architecture

Phase 2D extends the existing Phase 2B contract and semantic store. No production data schema, app, forecast path or inherited source artifact changed. `research/phase2d_20261217/observations.py` adds an isolated `ObservationArchive` wrapper around the existing `RawStore`, `CaptureStore` and `as_of_join` implementations.

The default permitted namespace is a dedicated child of `/workspace/bp-phase2d-data`. Repository paths, nested Git checkouts within the approved namespace, path escapes and resolved symlink escapes are rejected. Tests can explicitly supply a temporary approved namespace. The managed computer itself versions `/workspace` and `/tmp`; that machine-level Git root is not confused with the app checkout or an authorization to commit raw data. New archive directories are private mode 0700. This is an accidental-path guard, not a claim to withstand a malicious caller changing the approved configuration.

## Four layers and clocks

1. Original source bytes are content-addressed by SHA-256 in the isolated raw layer. Duplicate bytes reuse the same object; hash mismatches fail rather than overwrite.
2. Each local poll writes an atomic, immutable JSON receipt containing its source URL/ID, actual acquisition and first-observed clocks, HTTP status/ETag/Last-Modified/Retry-After, raw hash and normalization status. Receipt filenames are content hashes. Unknown publication is null. HTTP metadata never becomes publication time. Source-provided publication/revision claims and evidence references remain distinct normalized metadata.
3. Validated observations use the inherited immutable SQLite semantic history, canonical/provider/event identifiers, quality and missingness fields. Previous/new value chains preserve corrections. Identical clock-only or payload-only polls add no semantic observation and do not rewrite the first observation. Directory rosters and provider venue labels retain their limited semantics.
4. Frozen feature partitions and candidate/shadow records remain independent versioned products. The observation wrapper does not call a model, grade a game, write Git, or activate a scheduler.

Wrapper acquisition means the actual current local receipt/archival time; an upstream HTTP client may retain its earlier transport receipt separately. No caller can supply an earlier observation/acquisition clock or substitute the payload hash. Source evidence available now establishes knowledge only from the witnessed receipt forward, never historical availability.

## Concurrency and interrupted writes

The inherited `CaptureStore.record` already uses SQLite `BEGIN IMMEDIATE` per semantic transition. The new wrapper additionally holds a bounded OS process lock over schema initialization, raw receipt publication, batch normalization and per-record persistence. Eight independently spawned first-writer processes produced one semantic state and eight immutable poll receipts. A busy store fails after a maximum 30 seconds with a safe-retry reason; no unbounded wait or destructive recovery occurs.

All records are normalized and validated before semantic writes. Contradictory same-stream values in one batch are blocked rather than arbitrarily ordered. Each semantic record commits independently: the wrapper does **not** promise one all-or-nothing multi-record transaction. A simulated I/O interruption after the first record preserved that committed record; replay added only the missing second record. Receipts prove acquisition/normalization, not successful completion of an entire batch. This distinction remains visible in the receipt metadata.

Filesystem locks coordinate processes on one shared filesystem, not separate GitHub runners or distributed hosts. A future job must serialize the entire restore/capture/checkpoint cycle with GitHub concurrency and a reviewed durable backend. Independent runner copies cannot safely merge SQLite histories by last-writer-wins upload.

## Replay, quality and failure behavior

As-of retrieval reuses the existing formal knowledge/effective-time gates, including original first-observed/publication/revision clocks. Current receipts fail earlier historical cutoffs. Unverified or quarantined identity, future publication claims, malformed normalization, missingness and source failures cannot silently become valid features. A 429/403/failed fetch may retain a raw/poll receipt with zero semantic records. Credential-bearing URLs and HTTP source URLs are rejected. Update/delete triggers protect semantic observations, and readback verifies receipt filename hashes.

Thirteen deterministic tests passed, including 100 unchanged polls with byte-identical SQLite, concurrent first writers, transition/as-of retrieval, malformed schema, failure receipt, bounded lock, path/credential guards, triggers and interrupted-batch replay. The measured storage smoke is **synthetic only**: two semantic states, 103 receipts and no network request or real source observation. Canonical evidence is `evidence/operations/storage_validation_v2.json`; the original v1 measurement remains preserved. Real collector smoke results are reported separately.
