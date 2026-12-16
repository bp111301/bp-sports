# Phase 1 verification

**Deployment update (2026-12-16 UTC): Phase1 has since been approved, merged and deployed. Pre-deployment status below is historical. See [PHASE_1_DEPLOYMENT_REPORT.md](PHASE_1_DEPLOYMENT_REPORT.md) for final358-test CI, production verification, preservation evidence and residual risks. Phase2 has not started.**


Local implementation tests; no production CI or deployment success is implied.

| Check | Result |
|---|---|
| Final main suite in isolated scratch checkout | **343 passed**, 20.52s |
| Confidence shadow/projection frozen research safeguards | **31 passed** |
| Checkpoint1 input/research safeguards | **45 passed** |
| Checkpoint2 final/persistence/correction tests | **44 passed** before later bound tests |
| Checkpoint3 previews/registry/scope/scores | **50 passed** |
| Final registry/lock/CFB display follow-up | **25 passed** |
| NHL unreliable metric/narrative regression + preview delivery | **11 passed** |
| Companion NHL protection branch | **4 passed**, preservation checker passed |
| Existing protected files exact SHA256 comparison | **233/233 unchanged**,111,017,895 bytes |
| Original forecast cell/model/evaluation publishing guard | Passed against base753ee335b |
| External workflow action refs | **44** pinned immutable commit refs |
| Whitespace/error checks | `git diff --check` passed |

Main command (scratch root): `/tmp/bp-audit-venv/bin/python -m pytest -q tests`. Scratch contains an NFL bundle decoded from existing base64 fragments; implementation checkout remains unchanged. Historical main audit baseline was271; current343 includes additional regressions and latest baseline tests, not a claim of model improvement.

Confidence command: `python -m pytest --import-mode=importlib -q research/confidence_shadow_20261029 research/confidence_projection_20261028/test_projection.py research/confidence_projection_20261028/test_final_bundle.py`. Challenger safety uses normal pytest import mode separately; combining its local `cfb` imports with importlib mode fails collection and was corrected. An initial full-test invocation from `/tmp` also failed collection; rerunning from the scratch repository root resolved paths. Initial raw-fragment NFL assembly was corrected to the existing workflow's base64 decode. These were harness issues, not model changes.

Meaningful regressions include Seattle missing PP, invalid/unknown inputs, canonical reversed identities and archived hash-valid reversals, CFB postseason exclusions, duplicate grading, 100 unchanged actual NFL/CFB/NBA checks in temporary Git repos with zero Git changes, reviewed correction chains/changed opponents/winner review, 400-event correction batches without truncation, durable first observation and kickoff locks, safe reconstruction, preview overflow/hash/freshness/fallback and confidence suppression in fallback narrative.

Four existing NHL display assertions were updated because the authorized reliability contract now hides unverified percentages; raw saved probability and historical record assertions remain. A regression also caught a hidden bar retaining the old raw width; suppressed estimates now use zero width. The narrative fallback was explicitly fixed so it cannot repeat an unreliable percentage after the metric is hidden.

Local browser evidence: `evidence/local_ui/` contains reproducible Playwright scripts and structured observations. Tested NFL/CFB/NHL/NBA/CBB at390,768,1440px; first visible matchup per view, persistent dialog observed6.5seconds then closed using X; season records at all widths. See final SUMMARY.json for final cold-start outcomes and limits. Screenshots remain `/tmp/bp-phase1-ui` and are not committed. Browser timing includes intentional waits and is not a performance benchmark.

A retained imported UI module was discovered during the first long-running local process. The deployment revision guard now reloads the changed analysis/reliability helpers. Final browser verification uses a fresh process. Current remote feed data is read-only; new registry/preview paths are unavailable in production until approval, so fallback/unavailable states are expected and explicitly labeled.

Logs: `/tmp/bp-phase1-{checkpoint1,checkpoint2,checkpoint3,lock-followup,confidence-final,full-final,research-final}.log`. Reports preserve results; temporary logs/screenshots are session-local. Local frozen CFB sklearn runtime mismatch remains a documented limit; no incompatible artifact rewrite, full backtest, training or challenger promotion ran.

Review CI follow-up: the NHL companion initially hit an unrelated legacy NFL production job (pandas settlement dtype error). PR validation is now separate and read-only on both branches. Main PR #39 uses the same isolated full-suite approach, without refreshing or generating forecasts. Latest CI outcomes are recorded in PHASE_1_PROGRESS.md; older superseded checks remain part of GitHub history.

Final follow-ups:21registry/history tests pass, including a current QB-review flag blocking acceptance of an older clean NFL refresh.20NHL/detail/confidence tests pass after status-label and historical-spotlight copy clarification. Additional detailed-board geometry:15/15 sport×width views pass, with no exceptions, overflow, clipped probability/status labels or offscreen pick panels (DETAILED_SUMMARY.json). Main code commit4722cbde7 passed GitHub read-only CI with340tests; final refinement is checked again on its own PR head. Companion PR38 read-only validation also passed.

Final NHL input validation: an imputed-zero PP feature with a set missing-data indicator is rejected; malformed optional provenance/reference bounds fail closed.13targeted input/dashboard tests passed; final complete main suite343passed. No UI geometry or frozen forecast values changed.
