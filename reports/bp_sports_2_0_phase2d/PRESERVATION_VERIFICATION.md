# Historical preservation verification

The preparation baseline passed after an explicit fresh fetch of all six production refs at **2026-12-17T18:27:51.348590+00:00**. All **325 protected model/evaluation entries** and **25 ledger paths** passed comparison against the Phase 2A, Phase 2B and Phase 2C closing snapshots. Existing forecast fields, probabilities, identities, model versions and original prediction timestamps are protected by the inherited Phase 1 rules. Byte-preserved receipt prefixes are checked separately. Explicit permitted grading/result fields and legitimate append-only records remain allowed.

| Branch | Pinned preparation SHA |
|---|---|
| main | `bd55ff34cdbc58a7761c301bbf863f8e20c59213` |
| nba-v1-research | `d205365d365beff71fe0710c5c482faee404da79` |
| nba-v2-challenger | `df5c6d06d5cab0dd173532436edde4e024682c04` |
| nhl-v1-research | `3f2ee99b098fabe67cb247d80e21a4227ea74a6a` |
| cbb-v1-research | `7cdbc43ee3f90c82234143fa1c667435d7240a5b` |
| cbb-v2-challenger | `3925f2beb57e820ad62f557fa32372ca4372c6ec` |

Since Phase 2C, legitimate existing workflows appended 32 NFL receipt/ledger records on main and 12 NBA V1 prospective predictions. These are distinguished from edits to original forecasts. The preserved comparison details are in `evidence/preservation/baseline_v1.json`. The helper did not check out a production branch, run a model, grade a game or modify any production path.

The Phase 2D checkout inherits exact Phase 2C head `45258e61c4a172b9118dab2e58504fb17fa087f9`. All **3,724 inherited tracked files** are unchanged, including **195 Phase 2A artifact/test entries**, **216 Phase 2B additions**, and **200 Phase 2C additions**. The complete-tree check also protects production behavior, schedules, app sources, specifications, unsuccessful research outputs and prior reports.

Prior artifact verification passed **1,221 explicit hash references across 934 unique files**: the 195-file Phase 2C review catalog, published ZIP, all four canonical NHL team-model bundles, local NHL estimator/table manifest, and declared source/feature references. This verifies the frozen shot-quality candidate and research control without training or replacing either. Rights, current source freshness, historical-to-live parity and live inference remain separate checks owned by the readiness work; a matching artifact hash cannot grant those properties.

## Closing preservation procedure

Preparation is not closing verification. After implementation, fetch these six refs again:

```sh
git fetch origin \
  +refs/heads/main:refs/remotes/origin/main \
  +refs/heads/nba-v1-research:refs/remotes/origin/nba-v1-research \
  +refs/heads/nba-v2-challenger:refs/remotes/origin/nba-v2-challenger \
  +refs/heads/nhl-v1-research:refs/remotes/origin/nhl-v1-research \
  +refs/heads/cbb-v1-research:refs/remotes/origin/cbb-v1-research \
  +refs/heads/cbb-v2-challenger:refs/remotes/origin/cbb-v2-challenger
python -m research.phase2d_20261217.preservation closing
```

The helper writes a new `evidence/preservation/closing_v1.json` and compares fresh state to all earlier phases plus this phase's preparation baseline. It rechecks every inherited file and all declared prior artifact hashes. To retain another snapshot, choose a new `--output` path; existing evidence cannot be overwritten. Never roll back production ledgers to a stale snapshot.

## Isolated regression preparation

Only after code is stable, prepare a **new** scratch tree:

```sh
python -m research.phase2d_20261217.preservation prepare-regression \
  --scratch /workspace/phase2d-regression-20261217-v1 \
  --output reports/bp_sports_2_0_phase2d/evidence/preservation/regression_setup_v1.json
```

The helper copies code without Git/caches, decodes frozen NFL bundle fragments only inside scratch, and copies unchanged archived confidence fixtures into scratch runtime paths. It records source/test hashes and exact commands; it executes no tests, models or grading itself. Run both commands in the returned JSON from the scratch working directory, with numeric thread variables set to one. Main baseline is **535 tests**, before new Phase 2D checks; inherited legacy baseline is **46 tests**. Actual new results must be recorded from their completed logs rather than assumed from these baseline counts.

Do not use unrestricted repository-wide pytest collection: older unrelated research modules have colliding module names. Use the inherited main `tests/` suite and the eight explicitly named legacy modules. No original bundle, research artifact, forecast or evaluation is regenerated.

## Limits

This is a read-only Git/declared-file preservation check, not hosted production verification or continuous workflow reliability monitoring. Freshness holds at the recorded fetched SHAs and timestamps; existing production workflows may append later. Snapshot comparison uses the existing narrowly declared mutable grading/result fields rather than treating every blob change as corruption. Any genuine failure must be investigated and corrected before approval; no check is bypassed.
