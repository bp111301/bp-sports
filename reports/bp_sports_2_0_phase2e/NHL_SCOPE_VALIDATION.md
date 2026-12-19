# NHL eligible-scope validation

Phase 2E expanded the **read-only cached-snapshot audit** beyond the prior single Boston/St. Louis target. It did not expand live acquisition: current NHL terms prohibit unauthorized automated compilation and no express provider permission was established. No additional NHL request, semantic observation, forecast, source transition or qualification result was created. The original Phase 2D observations, weights and operational forecasts remain intact.

## Scope declared before evaluation

`scope_protocol_v1.json` declared the denominator at **2026-12-17T23:29:57.167880Z**: all regular-season events in the pinned Phase 2D calendar scheduled strictly after declaration plus 60 minutes and no later than declaration plus 24 hours. Every state, team and difficult case was retained. Four games qualified: New Jersey–Toronto, Edmonton–Dallas, Utah–Carolina and Ottawa–Chicago. No game was removed after checking feature availability. The first deadline expired during the audit and remained a blocked record rather than disappearing from the denominator.

The audit ran at **23:33:09 UTC**, over a roughly 192-second declaration-to-finish period, using the already acquired **18:39 UTC** source snapshot. Its source age was about 4.90 hours. This is one existing source snapshot, not observations spread across multiple days. The remaining future calendar slates are summarized separately as schedule metadata only; unplayed future histories were never synthesized.

## Measured cached input support

**0 of 4 declared games (0%) supported valid inference from the approved existing cache.** All four lacked required prior-game PBP; one additionally passed its T-minus-60 deadline. There were zero exclusions from the declared denominator and no forced probabilities.

| Game | Home / away provider IDs | Required prior PBP | Available cached | Blocked reasons |
|---|---|---:|---:|---|
| 2026020553 | 1 / 10 | 10 | 1 | invalid_target_or_cutoff, required_pbp_missing |
| 2026020557 | 22 / 25 | 10 | 1 | required_pbp_missing |
| 2026020558 | 68 / 12 | 10 | 2 | required_pbp_missing |
| 2026020560 | 9 / 16 | 10 | 0 | required_pbp_missing |

The four targets require 35 unique prior PBP games; only four are in the existing cache. The all-team matrix independently audits all **32 exact current provider IDs** at the same frozen statistical date, including Utah 68. It needs **85 unique prior games**, with ten cached and **75 missing**. Only Boston and St. Louis retain complete five-game caches, explaining why the earlier single-target smoke succeeded while this broader scope did not. This is cache support, not evidence that the source could not serve the missing games if properly authorized.

The mathematical Wilson interval for 0/4 is [0, 0.4899], retained as a descriptive calculation. It is **not a defensible confidence guarantee for future availability**: cache selection is nonrandom, teams repeat, source permission is unresolved and no multi-day collector ran. The observed 0% does not evaluate model accuracy or establish sustained reliability.

## Identities, chronology and failure cases

The original v4 research validator remains unchanged and blocks current ID 68. The separately versioned Phase 2D compatibility/source guard verifies68 as a current-season identity without mapping it to historical 59. Exact frozen weights, feature order/formulas and normalization remain untouched. Parent verification reused the prior 591-game / 48,372-attempt parity receipt and exactly replayed the earlier actual operational candidate/control probabilities within 1e-12; replay was not a new prospective forecast.

Every declared target retains canonical ordered identities, scheduled start/cutoff, required/available prior IDs, missingness, available event counts, geometry/manpower availability flags, source-receipt validation and blocked reasons. Missing event counts stay unknown rather than zero-imputed. No actual target goalie, participant, score or shot outcome is a pregame input. Unknown target goalies do not matter to this model's feature set.

Twelve new deterministic tests cover time-based scope boundaries, duplicate denominator prevention, Utah identity separation, all 32 missing-history accounting, previous-day embargo, expired targets retained as blocks, missing event data, stale/corrupt receipts, postponed games and invalid opponents. Inherited Phase 2D tests continue to cover raw-bound inference, rest/back-to-back recurrence, event context, source ordering, changes and partial failures. Synthetic cases are not new live observations.

## Rights and remaining operational work

Official terms were fetched by the Phase 2E policy review at 23:29:34 UTC: https://www.nhl.com/info/terms-of-service, SHA256 `cafe327a617da8060bc2a36095772c9122c0e14df0f2bf4f3293235de14250f7`. They prohibit unauthorized spidering/scraping/harvesting or other unauthorized automated compilation. No API-specific automated-use grant was found. See the authoritative SOURCE_APPROVAL_REGISTRY; owner consent alone cannot override the provider's restriction.

New data acquisition remains blocked pending express provider authorization or a separately verified permitted source. Filling the 75 all-team cache gaps is not authorized merely because HTTP previously worked. Continuous source freshness, recovery, full-scope 95% support, approved private retention/resources and explicit shadow approval remain unverified. No NHL collector or challenger is activated.

Evidence: scope_protocol_v1, parent_verification_v1, game_coverage_v1, all 32_history_matrix_v1, future_slate_snapshot_v1, scope_result_v1 and test_validation_v2 JSON under evidence/nhl. No raw provider bodies are included.

## Schedule-only back-to-back context

`schedule_context_v1.json` records the exact prior scheduled UTC-date gap for all eight team slots in the declared four games, using the unchanged frozen rest/B2B convention. None of those eight slots is a scheduled back-to-back in this pinned snapshot. Two additional deterministic tests verify a real prior-day schedule becomes B2B and that target/later-day schedules never supply prior rest. These fixtures are not new actual B2B observations. The complete focused suite passes **12 tests**; `test_validation_v2.json` and `tests_v2.txt` are authoritative, with the earlier ten-test receipt retained.
