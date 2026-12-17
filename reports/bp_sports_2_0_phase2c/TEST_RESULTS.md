# Test results

**535 main tests passed**, with nine inherited pandas warnings, in 24.94 seconds. **46 legacy research tests passed** in 1.73 seconds. No failing check was bypassed.

The 477-test Phase 2B baseline is retained with 58 new guards: NHL 14, NBA 10, football 11, CBB 10, capture 8, governance 5. These cover chronology, source-age and learner boundaries, target participants/outcomes, prior rosters/goalies, opponent updates, missing/stale inputs, calibration separation, immutable outputs, exact frozen JSON replay, observation capture/deduplication and specification integrity.

The suite ran in `/workspace/phase2c-regression-20261217-v1`. Frozen NFL bundle fragments were decoded and archived legacy fixtures copied unchanged only in scratch. Production artifacts and historical evaluations were not regenerated. Tests/source hashes and exact setup commands are in evidence/preservation/regression_setup_v1.json and evidence/tests/final_results_v1.json. Model/feature/capture/governance code matches the tested scratch. Administrative plot/report/archive helpers were exercised separately; no unnecessary rerun of the full suite was required for prose changes.

Independent saved-weight replay matched all NBA game-model predictions, all five CBB models, NHL serialized logistic models and football models within 1e-12. Sport evidence records limitations for nonserialized exploratory models. Real capture validation retained 78 observations, verified raw hashes, and unchanged replay added zero records with byte-identical SQLite. This is source-contract verification, not model qualification.

Input verification passed 964 references across 702 files. Fresh six-branch closing preservation passed for 325 artifact entries, 25 ledger paths and all 3,524 inherited files, including 195 Phase 2A entries and 216 Phase 2B additions. Existing legitimate production appends remain intact.

The review PR is stacked on the research branch. Existing main-only CI triggers may list no automated checks; local passing tests must not be represented as GitHub CI execution. No merge, production deployment or hosted challenger verification occurred.
