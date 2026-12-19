# Test results

- **388 main regression tests passed**,9existing nonblocking warnings,22.49seconds: repository CI command `python -m pytest -q tests/`. This includes358existing Phase1tests and30new research guards (NHL4,basketball6,football13,calibration7). Evidence: evidence/tests/main_final.txt.
- **46 expanded legacy confidence/research tests passed**,1.75seconds: explicit eight confidence/projection/shadow test modules. Unchanged archived CFB/NHLresult fixtures copied only into disposable scratch runtime paths; no result regeneration. Evidence: legacy_final.txt and legacy_cache_receipts.json.
- **169 declared new artifact/source hash entries pass**, including pinned Git inputs, saved independent weights/calibrators, predictions and output manifests: evidence/artifact_validation.json; read-only validator source in research/phase2_20261216/validate_artifacts.py.
- **325 protected model/evaluation artifact entries and25ledger paths pass preservation** across six branches, plus append-only receipt prefixes; every original tracked research/production/data file in this isolated tree unchanged. No workflow schedule, requirement or production source change. See PRESERVATION_VERIFICATION.md.
- Model-specific safeguards test train-only imputation, hash/no-overwrite guards, clock awareness and strict cutoff, minimum kickoff boundary, canonical ordered identities, feature-state timing, same-capture contradictions, missing/absurd feature fallback and no same-game outcome influence. Missingness stress evidence is descriptive, not a qualified serving fallback.

## Failures retained and disposition

Initial bare `pytest -q` collected unrelated old research modules with duplicate test_safety names and failed collection; use the existing configured tests/ scope. Expanded legacy test initially lacked runtime cache fixtures:45passed/1failed, then exact archived fixtures rehydrated into scratch and all46passed. Error logs remain in evidence/tests; no check was marked passed while failing. First378-test main run preceded additional NFLguard tests;388is final local canonical result.

NHLv1/v2 implementation bugs and calibrationv1 timestamp parsing failed before final model selection; fixed in fresh output versions with failed directories retained. Basketballv2/footballv3 correctness reruns preserve original weights/outputs and add strict source/clock/identity/serialization validation, with unchanged substantive metrics. Research scientific failures remain reported, not turned into passing qualification tests.

## Practical limits

Full regression used isolated scratch copy and decoded NFLbundle only there. No frozen weights loaded/refit through an incompatible producer runtime. New research binaries use the separate pinned research environment; hosted Python3.14 container inference was not tested and none was deployed. No live dashboard UI change was made, so Phase1browser results are background evidence, not falsely repeated as new Phase2verification. New review PRCI is read-only; its latest exact-head result must be checked independently before interpreting this local test report.
