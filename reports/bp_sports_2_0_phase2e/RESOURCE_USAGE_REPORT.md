# Collector resource controls and usage

The Phase 2D estimate of about 125 daily requests and 1.19 GB monthly transfer was a selected multi-sport scenario, not an approved or activated workload. Current source policy permits only the narrow nflverse release-metadata route with restrictions. NHL/ESPN/NBA/NFL source rights blocks are independent of the resource budget; a low request rate cannot waive them.

No recurring job was activated by the coordinator implementation. Its own integration evidence is synthetic: zero actual network requests, one semantic fixture observation, three fake HTTP calls and no real source observations. The root's actual metadata/private-storage pilot, if executed, has separate evidence and must not be inferred from these tests.

## Enforced coordinator ceilings

`research/phase2e_20261217/runner.py` provides a callable coordinator with a persistent SQLite control ledger. The dry-run CLI performs no request. A trusted adapter is supplied as code; a JSON file cannot import arbitrary code or call a model.

Before any transport:

1. Check collector enablement, reviewed source endpoint/fields/frequency and private raw-retention permission.
2. Check private storage, restore verification and free-or-cost-capped status. Automated execution additionally requires private durable unattended access, an actual current-runtime restore proof, and a checkpoint callback. A prior fixture restore does not authorize a fresh empty unattended archive.
3. Apply per-run and UTC-day request/body-byte ceilings, source-specific cadence, projected storage and normalized-output bounds. Quotas are shared across collectors in one control namespace.
4. Reserve the maximum response-body bytes and one request atomically, persist source cooldown, and checkpoint **before** contacting the provider. A crash preserves conservative reservations rather than refunding uncertain use.

The response wrapper meters every allowed redirect request separately. A redirected URL must pass policy again. HTTP 401/403 stops; HTTP 429 persists a deferred Retry-After date and never triggers immediate retries. A shorter Retry-After cannot reduce a stricter source interval. Transient 5xx/interrupted downloads have at most the configured two retries, exponential bounded backoff and the same request/day/deadline budgets. The reviewed metadata example uses **zero retries**.

Production HTTP requests use a main-thread POSIX deadline of at most 300 seconds, bounded socket timeouts and another deadline check after pre-transport checkpointing. Trusted pure adapters, checkpoint implementations and local cleanup also need bounded clients/job timeouts; this is not a promise of zero cleanup overhead. Existing process alarms or non-main-thread execution block rather than interfere with another application.

The client requests identity encoding and rejects unexpected compressed responses, preserving the inherited safe guard. Its raw reader bounds application response-body consumption; budgets are not claims about TCP/TLS/header overhead or a provider invoice. Unknown-length bodies at the hard limit block rather than read past it. Validated 304 cache confirmations retain actual 304 status, verify prior bytes and can count as successful checks without semantic transitions.

Normalized rows and serialized bytes are capped before persistence. Preflight/storage checks conservatively reserve raw HTTP/archive copies, normalized data, per-row index/receipt allowance and database overhead. A post-fetch check precedes observation writes. If a bounded write still exceeds the configured threshold, preserve evidence and block further collection; do not delete legitimate history. These are conservative application ceilings, **not** a filesystem quota or proof of account billing limits. The encrypted checkpoint store has its own separate hard capacity checks.

## Inactive metadata example

`runner_configs/nflverse_metadata.disabled.json` is outside `.github/workflows` and has `enabled: false`:

| Control | Limit |
|---|---:|
| Requests per logical run | 1 |
| Requests per UTC day | 2 |
| Minimum source interval | 43,200 seconds |
| Maximum response body | 500,000 bytes |
| Run/day response-body ceilings | 500,000 / 1,000,000 bytes |
| Local source/control namespace ceiling | 20,000,000 bytes |
| Normalized rows/serialized bytes per run | 1,000 / 1,000,000 |
| Core execution deadline | 60 seconds |
| Retries and automatic redirects | 0 |

At both maximum-sized daily responses this is at most 30 MB of application response bodies per 30 days, before header/protocol overhead. Two independently retained HTTP/archive copies could require up to 60 MB of raw local storage per 30 days without deduplication. Normalized state, receipts, indexes, control/health ledgers, encrypted whole-file checkpoints and backups are additional. Do not assume a compression ratio or linear checkpoint growth: repeatedly changed SQLite files create new encrypted content objects. A capacity gate can stop collection well before a monthly estimate is reached.

Two 60-second core runs daily suggest at most 60 core execution minutes per 30 days, excluding startup, checkpoint publishing and cleanup. Hosted runner rounding, account quotas, billing and storage capacity are not established by that arithmetic. No unattended account access or free recurring execution is assumed. The configuration is only an inactive review example and must be reconciled with actual verified storage/account ceilings before scheduling.

## Measured verification and recovery

Twenty-four focused tests passed. They cover denial before transport, private-storage/restore gates, checkpoint ordering/failures, daily quotas across restart, duplicate/concurrent runs, 429 and cadence, byte/schema/normalized-size limits, actual 304 provenance, compressed-response refusal, main-thread time interruption, reviewed metadata-field scope, and health integration. Four real spawned processes issue one logical fixture run.

`evidence/operations/runner_fixture_v1.json` additionally exercises actual local AES-GCM snapshot/restore through the storage implementation. It produced one fixture state, zero events from an unchanged repeat, retained the last success after 429, restored one observation, skipped a repeated run and refused further requests at the restored daily cap. The encrypted local store measured 538,328 bytes. This is not a remote private-store or continuous reliability test; the fixture key remains outside Git and the review packet.

A final run-state checkpoint failure returns `degraded_storage`, not full success, and does not create a health success timestamp. Health is a derived index; durable run events support conservative replay after restart. Acquired data, reservations and failure evidence remain retained. Recovery never overwrites an old complete tree or refunds an uncertain request. Hosted jobs also require exclusive restore/collect/publish concurrency and compare-and-swap checkpoint publication; local locks alone are not a distributed lock.

No external notification, paid API, workflow dispatch, scheduled run, model prediction or production write is performed by these modules.

## Final actual pilot and revised eligibility

The earlier release-only description and 24-test count above describe the initial coordinator version. Canonical registry v2 additionally permits repository metadata; final runner coverage is 27 tests (included in 703 main passes). The two source types share one persisted global request budget key, maximum 2/day, while repository metadata is capped at 1/day and a minimum 86,400-second interval. Old release reservations and its 43,200-second minimum persist.

Actual source data requests: two total across UTC December 17–18, not two same-day or multi-day reliability tests. The first consumed zero response-body bytes but conservatively reserved 1,048,576 bytes; the second consumed 6,498 bytes and yielded one publisher-availability observation. Source counters exclude separate policy-document reviews and private Git/API operations. No assets or sports tables were fetched. Actions minutes: zero. No new paid resource, schedule or purchase.

The successful repository manual run used a 65,536-byte response cap, one request/run and day, zero retries, 180-second core deadline, 32 MiB local namespace, 10 normalized rows/16 KiB normalized output and 8 MiB encrypted checkpoint/transport-tree ceiling. At 1/day the response-body ceiling is approximately 1.88 MiB/30 days; measured one-body size extrapolates to 194,940 bytes/30 calls, not a guarantee. A 180-second deadline suggests 90 core minutes/30 days, excluding startup, Git/checkpoint/cleanup and hosted rounding. No monthly billing claim follows. Checkpoint history can grow faster than source content because changed SQLite files are retained as immutable objects; stop at capacity rather than delete history.

Repository pilot elapsed 12.40 seconds including private checkpoint/restore steps in its reported interval; source runner resource metric 5.91 seconds is narrower. Latest encrypted checkpoint tree: 387,024 bytes, below 8 MiB. Initial separate fixture checkpoints: 17,831 bytes. These are tree sizes, not complete Git history/transfer or account-storage measurements. Costs could arise if private Actions exceeded allowance or paid services were enabled later. Since account limits remain unverified, automatic execution is disabled.
