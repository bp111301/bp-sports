# NHL Phase 2E evidence versions

- `scope_protocol_v1.json`: declaration before feature coverage evaluation, four fixed target IDs and time bounds.
- `parent_verification_v1.json`: read-only inherited weight/source/raw hash checks and exact earlier operational replay; not a new forecast.
- `scope_result_v1.json`: authoritative cached-snapshot coverage at23:33UTC, 0/4, one additionally expired cutoff; no exclusions, no network/new observations/forecasts.
- `game_coverage_v1.json`, `all32_history_matrix_v1.json`, `future_slate_snapshot_v1.json`: denominators, missingness and one cached calendar's future-date metadata. These are not multiple-day observations.
- `schedule_context_v1.json`: cached UTC schedule rest/B2B metadata, zero B2B team slots in the actual declared scope.
- `test_validation_v2.json` / `tests_v2.txt`: 12 focused tests and current source/test hashes. Earlier v1 ten-test receipt retained unchanged.

New scripted NHL source acquisition is blocked by provider permission; consult the authoritative Phase 2E source approval registry. No Phase 2D artifact, source, record, weight or operational forecast changed. No shadow activation.
