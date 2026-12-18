# Phase 2E test results

Actual final runs in isolated scratch `/workspace/phase2e-regression-20261218-v1`:

| Suite | Result | Duration |
|---|---|---|
| Main `python -m pytest -q tests/` | 703 passed; 9 warnings | 60.71 seconds |
| Eight inherited legacy research modules | 46 passed | 1.93 seconds |

The 619-test Phase 2D main baseline plus 84 new tests accounts for 703. New coverage: storage 14, health 14, policy 14, NHL 12, runner 27, metadata-pilot guards 3. Tests cover private restore/authentication/tamper, source scope, denied activation, hard quotas and shared budgets, concurrent deduplication, restart/crash reservation, outages/429, bounded response/schema writes, stale health and semantic incidents, NHL missingness/cutoffs/identities and historical preservation. Fixture source calls are not live provider collection.

Scratch construction, exact commands, frozen-bundle reconstruction hash, unchanged legacy fixture copies and all tested source/test hashes are retained in `evidence/preservation/regression_setup_v1.json`. Numerical thread limits were set to one. Reconstructed model files and runtime fixtures were written only in scratch. Final logs are in `evidence/tests/`. Existing pandas concatenation warnings remain; there were no failed tests.

Actual network/private operations are separate: encrypted remote backup/fresh restore; disabled private workflow-write capability probe; release metadata safe stop; repository metadata success; private restore and restart duplicate skip. No hosted Actions execution or browser verification was performed. No CI result is inferred from local pytest. The final research PR/check state is recorded separately in publication evidence.

Fresh closing preservation passed (`evidence/preservation/closing_v1.json`), including legitimate concurrent appends across six production/research refs. This is a sampled verification at its recorded timestamp, not a permanent guarantee against later writers. NHL cached scope verification does not constitute new live event coverage.
