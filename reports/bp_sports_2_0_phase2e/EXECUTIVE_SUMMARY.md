# Phase 2E implementation and controlled pilot

Implementation is complete for review; automatic collection rollout is blocked, not achieved. No new collector, schedule, model or dashboard change is running in production. No provider agreement was accepted and no paid resource was purchased.

Private encrypted Git-backed checkpoints were published to an existing owner-controlled private repository and independently restored. This establishes a working manual backup/restore path, not durable unattended key custody or runner access. A separate nondefault private capability branch contains a dispatch-only workflow with every job disabled; it was neither merged nor dispatched. Public production workflows and schedules were unchanged.

Two bounded publisher-metadata requests used the same persisted/restored control ledger. The release route returned HTTP 200 with a declared body exceeding 1 MiB; it was blocked before reading the body, retained its conservative quota reservation, and was not retried. The distinct repository-availability route succeeded with 6,498 response bytes and one semantic observation. A fresh private restore preserved the observation, quotas and health, and skipped a repeated logical run without another request. This is repository metadata, not football statistics, release freshness, injuries or prospective model performance. The calls crossed UTC midnight; they do not establish sustained or multi-day reliability.

| Sport | Eligible source scope | Automatically active | Disabled scope | New current-source observations | Storage / monitoring | Blockers |
|---|---|---:|---|---:|---|---|
| NFL | Two restricted nflverse publisher metadata endpoints | 0 | Both metadata schedules; NFL injury/statistics collectors | 1 repository metadata observation; 0 football observations | Private restore verified; actual on-demand health | Release body cap; recurring budget/access/key custody; provider rights |
| CFB | No approved automated sports feed | 0 | Sports collectors | 0 | Shared infrastructure tested, no current capture | ESPN/source permission |
| NBA | No approved automated sports feed | 0 | Injury/document collectors | 0 | Shared infrastructure tested, no current capture | Provider restrictions; manual-only document scope |
| NHL | No approved new scripted sports feed | 0 | Live collector and challenger shadow | 0 | Cached audit and fixture health only | Source rights; event coverage; continuous freshness; Gate B |
| CBB | No approved automated sports feed | 0 | Sports collectors | 0 | Shared infrastructure tested, no current capture | ESPN/source permission |

The expanded NHL cached audit covered four predeclared eligible games: 0/4 supported valid candidate/control inference, 95% Wilson interval 0–48.99%. All four lacked required event history; one cutoff elapsed during the audit. No games were excluded. All 32 teams, including current Utah identity, were assessed for cache coverage. Gate B remains unmet; separate NHL shadow approval is not recommended yet.

Regression results: 703 main tests and 46 legacy tests passed. Fresh preservation checks passed for 325 frozen entries, 25 ledger paths, all 3,863 inherited files and 1,475 explicit artifact references. Legitimate concurrent production appends were retained. No frozen weights, original forecasts or historical evaluations were modified.

Existing successful NFL/CFB/NBA/CBB workflow evidence was reviewed. Two pre-existing research failures remain: confidence shadow's NHL HTTP 400 and an NHL experimental-ledger build failure whose exact exception was unavailable through the logs integration. Hosted Streamlit, all live sport pages, and future notification volume were not independently verified in this phase.

Phase 3 read-only interfaces and handoff are prepared. Phase 3 has not begun; data collection and NHL qualification remain incomplete. See the remaining blockers, owner checklist and deployment report for the precise next gates.
