# Production isolation and current operational evidence

Phase 2E uses a new research worktree rooted at the preserved Phase 2D head. Its preparation check protects all 3,863 inherited files and the six production branches. New collection paths and run identities must remain separate from public predictions, models, live scores and grading. No public dashboard design, production model or existing workflow schedule was changed by the preparation work.

The remote research stack remains unmerged: PR44 Phase 2A targets main; PR45 targets Phase 2A; PR46 targets Phase 2B; PR47 targets Phase 2C. Their latest SHAs match the preserved heads. PR44's latest validation check succeeded and its update job was intentionally skipped; PR45–47 have no automatic check rollup. That is not a CI pass for a future release. A specifically eligible collector release must be a minimal new PR from fresh main, with required checks and preservation revalidation; it must not merge historical model experiments into production.

## Read-only workflow inspection

`evidence/preservation/production_operations_v1.json` records 200 recent run metadata entries, selected successful job steps, research heads and existing failures. No workflow was dispatched. The following successful runs did execute meaningful capture/generation/grading steps rather than merely return a green gated result:

| Sport/path | Run | Actual verified steps |
|---|---|---|
| NFL V4 | [50070913287](https://github.com/bp111301/bp-sports/actions/runs/50070913287) | Frozen bundle restore, source/context refresh, final settlement, pregame slate build, coverage/freshness and frozen-rule checks |
| NBA primary and existing availability pairs | [50179448239](https://github.com/bp111301/bp-sports/actions/runs/50179448239) | Regular-season capture/grading, operational capture check, separate availability pairs and eligible injury picks |
| CFB V1 and existing candidate | [50096624968](https://github.com/bp111301/bp-sports/actions/runs/50096624968) | Frozen guards, current sources, V1/candidate settlement, scope-aware slate and separate receipts |
| CBB and existing paired challenger | [50169425373](https://github.com/bp111301/bp-sports/actions/runs/50169425373) | Archived forecasts/finals, existing feed, fixed paired capture/grading and preserved ledgers |

The most recent NFL update run [50167458170](https://github.com/bp111301/bp-sports/actions/runs/50167458170) was green but its actual generation steps were skipped by the pregame-window gate; it cannot independently prove generation. The morning run above provides that evidence. Recent score/status refresh, official score reconciliation, matchup-preview and existing NHL goalie capture/paired runs also succeeded. A running watchdog/final-check run is reported as in progress, not as a successful conclusion. Saved NHL reliability state is separately `ok`; it is not proof that all NHL research jobs work.

## Existing failures — no blanket healthy claim

The same-input confidence shadow run [50160224850](https://github.com/bp111301/bp-sports/actions/runs/50160224850) failed in paired capture. Saved health records an NHL `HTTP Error 400: Bad Request`; the collector raises a nonzero exit when source/provenance errors remain. The always-run persistence step succeeded, preserving valid other-sport receipts and health. Eighteen start-time reviews and one acknowledged identity quarantine are warnings and remain excluded where required; they are **not** the cause of that nonzero exit and must not be cleared to silence notifications. An earlier run50104144186 also failed.

The NHL experimental ledger run [50110914549](https://github.com/bp111301/bp-sports/actions/runs/50110914549) failed in its build/capture/settlement step after dependency, safety, historical-input and current-schedule steps succeeded. Its final commit step was skipped. The exact exception could not be independently read because the GitHub log redirect backend returned403; annotations and step conclusions were available. No signed log URLs or credentials are retained in evidence. Source inspection alone does not prove which specific API URL failed.

These are existing research-workflow failures, not newly activated Phase 2E jobs. No failing check was bypassed and no frozen model, historical row or identity quarantine was changed. Root review must decide whether a narrowly scoped source reliability fix is warranted under Phase 2E; a green preservation result does not repair these failures.

## Remaining verification boundaries

No hosted Streamlit browser session, real collector deployment or sustained reliability SLO was verified here. Existing regression AppTests may verify the unchanged app locally at the release checkpoint. Phase 1 writer/watchdog concurrency groups must be retained; new collection must not add main-branch data writers or uncontrolled restore/upload races. Collector rollback must stop only the new component while preserving every legitimate production append and new research receipt. See the deployment and rollback reports for any later actual release status.
