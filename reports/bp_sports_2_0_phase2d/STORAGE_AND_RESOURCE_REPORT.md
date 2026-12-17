# Storage and resource report

No paid service, subscription or compute was purchased. Existing CPU/Linux research resources were used. Bulk source bytes and SQLite remain outside the GitHub repository under `/workspace/bp-phase2d-data`. This local directory is useful for the implementation smoke; it is not independently verified durable hosting or a backup guarantee.

The event-aware proposal budgets a small selected scope: four directory teams per sport, two NFL forecast venues, eight NHL completed games/day and four CBB completed efficiency samples/day. These are explicit workload assumptions, **not** complete league coverage or assertions that every source is operational. Schedule/event polls run only around relevant slates; official NBA injury index polling is 15 minutes over a six-hour example window, and document bodies are acquired only when a new source version appears. Unverified announcement sources are not silently added to the operational budget.

| Sport | Average requests/calendar day | Requests/30 days | Transferred MB/30 days, assumed |
|---|---:|---:|---:|
| NHL | 32.00 | 960.00 | 159.00 |
| NBA | 46.00 | 1380.00 | 192.00 |
| NFL | 8.00 | 240.00 | 26.57 |
| CFB | 4.00 | 120.00 | 22.29 |
| CBB | 17.14 | 514.29 | 105.43 |
| Total | 107.14 | 3214.29 | 505.29 |

Exact family/window/day/payload assumptions and arithmetic are in `evidence/operations/resource_estimates_v1.json` and the disabled source schedule JSON. Average requests are fractional because some collectors run on fewer days/week. These planning values must be revised for actual approved scope and measured response sizes; rate limits and rights take precedence over the proposed intervals.

With 10–100% of downloaded bytes unique, raw storage is roughly 50.5–505.3 MB/month under this example. Highly dynamic HTTP bodies can defeat content deduplication; 100% uniqueness is possible. At the generic 1.5 MB/request bound the theoretical raw transfer upper scenario is about 4.82 GB/month for 3,214 requests, not the expected payload assumption. Receipt and normalized semantic history add storage: a planning range of 100–1,000 semantic changes/day at 1–2 KB each is 3–60 MB/month, plus roughly 3–10 MB/month receipt metadata. These are assumptions, not measured prospective change rates or compression guarantees.

The synthetic archive measured 146,416 bytes for two semantic states and 103 poll receipts, including a 24,576-byte SQLite file; it made no network requests. Identical polls still retain separate audit receipts, while raw bytes and semantic states deduplicate. The test is not a provider-scale storage benchmark. Preserve all required evidence and compress closed JSON/Parquet partitions without changing original payload hashes. Separate manifests record compressed-container hashes and original object hashes.

Shared-window batching at 24 runs/day costs 360, 720 or 1,440 wall-clock minutes/30 days for assumed 30-, 60- or 120-second runs. Longer disjoint sport windows or 48 daily batches can double this. GitHub billing minimums, job rounding, OS multipliers, included minutes, storage quota, repository plan and private backend pricing are unverified. These are not billing quotes or promised zero-cost continuous operation. Paid overages require owner approval; configure budget limits before activation.

Retention must preserve semantic history throughout qualification/audit. Keep source-specific raw payloads privately only as usage rights permit, with sufficient evidence for reproducibility. GitHub artifact expiration and cache eviction cannot delete the sole source of prospective first-seen evidence. A durable private checkpoint/backup, access controls, restore drill, lifecycle/retention policy and serialized restore/upload mechanism remain required before unattended workflows. No backend has been selected, provisioned or purchased.


## Richer injury-source budget reconciliation

`evidence/operations/resource_reconciliation_v2.json` extends the original scoped scenario with 18 daily ESPN NBA injury polls: six hours, every 20 minutes. The sampled body was 1,259,198 bytes, substantially larger than the assumed official index/PDF responses. The expanded estimate is 125.1 requests per day, 3,754 per 30 days, and about 1,185 MB per month transferred if all bodies change. Unique raw storage could be 10–100% of that, plus receipts and SQLite. These are assumptions, not measured continuous usage.

For 24 batches per day, wall-time sensitivities are 540, 900 and 1,620 minutes per month at 45, 75 and 135 seconds per batch. Billed-minute rounding, runner/account quotas and storage charges remain unverified. The source registry's 68 active-day requests describe another overlapping selected scope and must not be added again. No purchase, free-hosting promise, full-league coverage or scheduler activation is implied.

Authoritative physical-storage supplement: `resource_reconciliation_v3.json`. The current HTTP cache and observation archive retain separate copies. At the stated 10–100% unique-body assumption, budget roughly **0.24–2.37 GB of physical raw storage per 30 days**, plus receipts, SQLite and backups. Transfer remains about1.19GB. No compression or cross-store deduplication savings are assumed. Future deduplication must preserve all source paths/hashes and receipts through an explicit migration.
