# Phase 2D implementation findings

The implementation portion is complete: current-source acquisition, NHL parity/local inference, immutable observations, an isolated registry, correction-aware monitoring and inactive evaluation/activation configurations are implemented and tested. **Nothing was scheduled, promoted, merged or deployed; Phase 3 did not begin.** Owner-only storage/rights/activation decisions and future independent evidence remain separate.

| Sport | Operationally exercised collectors | New semantic observations | Verified availability | Outstanding limits | Candidate / shadow readiness | Next action |
|---|---|---:|---|---|---|---|
| NHL | Official schedule/PBP, completed team/goalie facts | 41 | 25 payloads; 10 required PBP games; archived/current parity | One target; full-scope coverage, continuous freshness, private retention and rights unverified | Original validator blocked; compatibility version locally works; Gate B incomplete | Approve scoped data preparation only after storage/rights review |
| NBA | Provider injury statuses; official PDF receipts | 114 | 112 exact provider statuses plus two documents | No official-player crosswalk or game-roster proof; automatic index blocked; no observed transition | Existing models retained; failed new candidates inactive | Collect permitted timed statuses; keep unknown statuses unknown |
| NFL | Official injury/practice tables | 278 | 8 QB and 41 OL rows; exact official player paths | 268 game statuses unknown; GSIS/PFR crosswalk absent; weather403 | Frozen V4 retained; no new shadow candidate | Resolve source identity and forecast access without tuning old failures |
| CFB | Current affiliation/aggregate team statistics | 2 | Selected-team sample; empty current slate explicit | No verified QB/opt-out/coaching availability; no postseason model support | Frozen V1 retained; bowls remain unsupported | Collect verified future evidence; retain quarantine |
| CBB | Events/venues, current affiliation/statistics | 12 | Ten event identities plus two selected-team facts | Provider venues are not verified true neutral; no game roster | Existing frozen model/challenger retained; no new shadow | Build dated venue/affiliation/roster evidence |

Operationally exercised means bounded current-source acquisition/parsing/storage/replay. It does not establish continuous operation or independently verified game availability. The447 observations are semantic records, not447 games; NHL raw payload/game/shot counts are reported separately. Publication clocks remain unknown and no live injury/goalie transition is claimed.

## NHL result and exact remaining gate

The strict original Phase 2C research validator rejected current official Utah ID68 versus historical59. That failure is preserved. A separately versioned adapter pins32 authoritative current IDs without aliasing or transferring history; weights, feature formulas/order and normalization remain unchanged. Archived591-game/48,372-attempt parity and saved probability replay pass. Ten current required prior games provide831 eligible attempts, with no required missingness in that bounded sample.

A genuine future STL-at-BOS operational smoke generated actual2026-12-17T18:47:03Z before the23:00Z cutoff: raw Boston probability65.525%, research control62.525%. No failed Platt calibration, target-game outcomes or actual starter was used. The smoke is excluded from qualification/public totals. Candidate-plus-control inference took1.229ms locally; this is not hosted latency.

Gate B remains incomplete for the compatibility envelope: only one target was exercised, so >=95% scope coverage/outage behavior is unestablished; continuous freshness/recovery, approved durable private retention, rights/scope/alerting and version/protocol review remain open. Neither prior prospective superiority nor confirmed goalie information is required for this shot-quality candidate. Raw bounded sanity checks pass; prospective calibration remains an evaluation objective. The original v4 remains blocked on the current identity boundary.

## Completed infrastructure and validation

ObservationArchive reuses the Phase 2B contract, adds process locks and immutable poll receipts, and preserves semantic first-seen clocks.100 unchanged polls produce no semantic events or database changes. Eight simultaneous first writers produce one state with eight receipts. Interrupted per-record batches replay safely. The registry enforces immutable originals, append-only revisions/schedules/blocks, lock-time cutoffs, exact model identities, final-only grades and official correction provenance. All cohorts remain inactive. A read-only binding resolver verifies actual local source content/receipt/clock consistency; it does not certify provider rights or game availability.

Monitoring exposes daily/weekly/rolling7/30/cumulative JSON/CSV, initial/closing forecasts, paired controls, coverage and corrections. Matching requires the same ordered game/cutoff and creation within300seconds. Fixture outcomes are clearly synthetic. Poll freshness is separately derived from receipts; a failed poll does not refresh success or rewrite an observation's first-seen clock.

619 main regression tests and 46 legacy checks passed. Fresh six-branch preservation protects325 artifact entries,25 ledgers and all3,724 inherited files, including195 Phase 2A entries,216 Phase 2B additions and200 Phase 2C additions. Legitimate production appends remain intact. No hosted deployment/continuous collection was verified.

## Resources and next decisions

A reconciled selected-scope scenario estimates125requests/day,1.19GB/month transferred, roughly0.24–2.37GB/month physical raw storage plus receipts/database/backups, and540–1,620 monthly runner wall minutes under explicit latency assumptions. This is not a billed quote; account quotas, rounding, storage charges and actual cadence remain unverified. No paid service was purchased. Current HTTP/archive duplicate copies are included in the storage bound.

No installed collection workflow is ready for unattended activation yet. Disabled review configuration sits outside .github/workflows without triggers/jobs/entrypoint. Technical manual collectors can support a limited separately approved rollout after private durable storage/restore, scope and source-policy review. See OWNER_APPROVAL_CHECKLIST for separate A collection, B eligible NHL shadow, C future promotion and D Phase 3 decisions. Phase 3 can be approved independently using the read-only interfaces while future model evaluation continues.
