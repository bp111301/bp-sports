# Test results

**477 main tests passed**, with 9 existing nonblocking warnings, in 22.96 seconds. This retains the 388-test Phase 2A baseline and adds 89 Phase 2B guards: core 24, NHL 22, NBA 11, football 22, CBB 10. The configured command is `python -m pytest -q tests/` in an isolated scratch copy.

**46 legacy confidence/research tests passed**, in 2.21 seconds. The expected archived result fixtures were copied unchanged into the scratch runtime paths. Frozen NFL bundle fragments were base64-decoded only inside scratch. No production artifact or historical result was regenerated.

Tests cover as-of knowledge/effective clocks; future corrections; date-only and naive timestamps; target/future/same-day exclusion; transfers/seasons; canonical IDs and team orientation; unknown/confirmed goalie evidence; missing denominators and legitimate zero counts; venue ambiguity; raw hashes; immutable stores; same-clock conflicts; incremental partitions; 100 unchanged polls; 401/403/429 and redirect handling; strong/weak validators; interrupted downloads and safe resume/restart.

Real-source contract integration recorded 52 facts across five sports. Second unchanged capture added zero events. None was eligible for earlier historical formal cutoffs; 42 precisely timed facts became known only after actual capture, and ten older date-only CFB records remained blocked. This tests data contracts, not model forecasts or historical publication claims.

Declared local source/feature integrity: 964 references across 702 unique files passed SHA256 validation. Full historical preservation and tested-source attestation are documented separately. New report/integrity/probe helpers were compiled and exercised directly; the standalone NFL injury probe validated real schema/ID/missingness without altering tested feature functions.

Meaningful failures were resolved rather than bypassed: initial clock-only semantic churn was fixed by separating receipts from state; the first integration stopped on date-only CFB precision instead of inventing midnight; new NHL/NBA/CFB/CBB transforms were corrected and versioned after review. NHL's temporary local intermediate CSV path mistake was restored to exact prior hashes and explicitly annotated. No Phase 2A or production artifact changed.

The planned review PR is stacked on the Phase 2A research branch. Existing automated PR validation is configured for main targets; no scheduled workflow or unrelated CI configuration was added to force a run. Do not mistake local regression evidence for an automatic GitHub check on a different head. No failing check was bypassed and no production merge is authorized.
