# Collection health monitoring

The persistent local health monitor is implemented and fixture-tested. **No scheduled health job, automated collector or external notification sender is activated by this component.** Runner/deployment status must come from the reviewed rollout controller, not the existence of this code. Actual activation decisions remain subject to the source, storage and resource gates.

## Implemented behavior

`HealthStore` records append-only collector configurations, attempt receipts and semantic health transitions in isolated SQLite. Initialization and writes are protected by a process lock and immediate transactions; duplicate `(collector, attempt_id)` records are idempotent, while conflicting reuse rejects. The database binds fixture, operational or archive-replay classification and rejects attempts to reopen fixture state as operational. Update/delete triggers protect existing rows.

Per-collector snapshots expose last attempt, last successful collection, age of the last success, latest source availability/HTTP status, consecutive failures, schema and identity conflicts, missing required data, resource totals/reporting completeness, latest storage capacity metrics, semantic deduplication rate and explicit coverage counts. Unknown resource or coverage values remain null; zero is used only when actually reported. A valid empty slate can be a successful collection with zero normalized rows.

States are `healthy`, `delayed`, `stale`, `temporarily_unavailable`, `blocked`, `disabled` and `under_review`. A failed or rate-limited poll never refreshes last success. Critical schema/identity conflicts block; outdated success becomes stale even after subsequent failures. `check_health()` records time-driven changes without inventing another poll. Read-only `snapshot()` computes current status without writing history or implying a scheduled monitor ran.

Collector configuration separates desired enablement from actual automation. `activated` defaults false and requires an explicit activation reference in addition to approved/enabled configuration. This is a structural safeguard, not independent authentication of an arbitrary caller's deployment claims. The trusted rollout controller must supply actual evidence. Unreviewed/disabled collectors cannot become operationally active merely because a manual sample succeeded.

## Incidents and recovery

Incident events record opening, meaningful state/reason/HTTP changes, recovery and suspension. Repeated unchanged failures, clock-only changes, increasing counters and retry-duration text do not create another semantic incident. Stable reason codes are preferred. Daily receipt rows remain available for counters and audit, while owner incident history stays concise. Every incident marks `external_notification_sent: false`.

Temporary failure, rate-limit and missing-data outcomes can recover on a later successful bounded attempt. Root runner/resource controls own retry/backoff and storage restore; the health monitor records their results rather than independently repeating network requests. No notification service or expense is introduced. Local JSON and Markdown owner summaries can later feed an approved GitHub step summary or Phase 3 read-only display.

## Verification

Fourteen focused tests passed in 1.05 seconds. They exercise failed-poll freshness, unchanged incident deduplication, one recovery event, stale ticks, 429 delay, disabled/reviewed states, source/schema/identity conflicts, immutable restart/idempotence, concurrent initialization/duplicate writers, clock/secret/counter guards, fixture-mode isolation, unknown resource accounting and equal-clock append order.

The canonical synthetic smoke records four attempts, outage/recovery/staleness, persisted state and zero activation/notifications. Separately, a read-only inspection verified **20 actual Phase 2D archive receipts and 406 already captured semantic observations**. Those receipts' hashes and normalized persistence were checked; original archive bytes remained unchanged. This was **zero new network requests and zero new observations**, not a live continuous health test or a fresh source-permission determination. Complete success evidence was available for every validated receipt in that sample; normalization receipts alone must not generally be treated as proof of a fully committed multi-record batch.

Canonical evidence is `evidence/health/*_v4.json`, `*_v4.md` and `final_validation_v1.json`; VERSION_INDEX explains retained earlier stages. Unknown publication timestamps remain unknown. Health success clocks describe actual recorded collection, distinct from provider publication and semantic first-seen clocks.

## Operation and limits

The runner API is `configure_collector(...)`, `record_attempt(...)`, `check_health()`, `snapshot()` and `owner_summary()`. Attempt clocks are store-owned; operational code cannot inject fixture clocks. The pure `health_report(events, as_of, thresholds)` reducer supports clearly classified trusted archive/fixture readback. The CLI reads an existing canonical database and does not initialize a missing store or install a daemon:

```sh
python -m research.phase2e_20261217.health --database /workspace/bp-phase2e-data/APPROVED_STATE/health.sqlite
```

Health state needs the same approved private durable backup, restore and retention as observation/runner state. A local process lock cannot coordinate independent runner snapshots in remote storage. If the collector or monitor is not actually running, the owner summary must say disabled/under review or stale rather than claim continuous reliability. This assignment's real activation status is authoritative in COLLECTOR_ACTIVATION_REPORT and DEPLOYMENT_REPORT.
