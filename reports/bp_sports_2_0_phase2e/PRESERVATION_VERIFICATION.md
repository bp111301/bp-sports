# Historical preservation verification

The Phase 2E preparation baseline passed after a fresh explicit fetch of all six production branches. At `2026-12-17T23:30:28.752178+00:00`, comparisons against the Phase 2A, 2B, 2C and 2D preservation snapshots each passed for **325 protected model/evaluation entries** and **25 historical ledger paths**. The isolated working tree preserves all **3,863 inherited files**, including 195 Phase 2A artifact/test entries, 216 Phase 2B additions, 200 Phase 2C additions and 139 Phase 2D additions.

| Branch | Fresh preparation SHA |
|---|---|
| main | `3485c31c70c774bc39a32fd0644edec193621524` |
| nba-v1-research | `119c59e7d626e8c356233a6ec66c4dce4593a52d` |
| nba-v2-challenger | `1904cf7a2171bc0d94f138d33ab0ed86b1d2d543` |
| nhl-v1-research | `53ddacfd953c1d79a20bd5d925ef3fc3d6c7b02b` |
| cbb-v1-research | `fcaf2d14e18ba4606af07ea1189b6ae213c405df` |
| cbb-v2-challenger | `9e9b3510b314140204d589de4856825d030f3425` |

The original tree is Phase 2D head `3bca589259854922d6bf570a9f0d39e2161ac3ca`. Every inherited tracked path is compared byte-for-byte, including index and unstaged edits. New Phase 2E files are allowed. Production comparisons reuse the Phase 1 protection rules for immutable forecast fields and receipt prefixes, permitting legitimate existing-workflow appends and allowed grading changes. Relative to Phase 2D, examples include three new NBA availability rows, 95 CBB prospective rows and four CBB paired rows; originals remained preserved.

The published Phase 2C/2D catalogs, ZIPs, NHL candidate bundles, local model/data manifests and declared source hashes were rechecked: **1,475 explicit references across 1,128 unique files**, with no errors. This verifies declared content, not licensing, freshness or model qualification. No inherited evidence is overwritten.

Machine evidence: `evidence/preservation/baseline_v1.json`. The new helper is `research/phase2e_20261217/preservation.py`. It performs no model fitting, prediction generation, grading, source acquisition, checkout or reset. Snapshot output paths are write-once.

## Closing verification

Preparation is not a release closing check. Immediately before release, fetch these exact refs into their corresponding `origin/` names: `main`, `nba-v1-research`, `nba-v2-challenger`, `nhl-v1-research`, `cbb-v1-research`, `cbb-v2-challenger`. Then run:

```sh
python -m research.phase2e_20261217.preservation closing
```

The closing helper compares fresh production data against Phase 2A–2D and this phase's baseline, revalidates inherited artifact hashes and all original paths, and writes `evidence/preservation/closing_v1.json`. Choose a new `--output` path for another immutable check. A legitimate new forecast or grade must never be removed to make a comparison pass.

## Regression isolation

After implementation source stabilizes, prepare a new scratch tree:

```sh
python -m research.phase2e_20261217.preservation prepare-regression \
  --scratch /workspace/phase2e-regression-20261217-v1 \
  --output reports/bp_sports_2_0_phase2e/evidence/preservation/regression_setup_v1.json
```

The helper copies source, decodes the inherited NFL V4 bundle fragments only in scratch, copies unchanged archived CFB/NHL confidence fixtures only to scratch runtime locations, and records hashes. It runs no test itself. Execute the exact main and eight-module legacy commands returned in the setup JSON from scratch, with OpenBLAS/OMP/MKL threads set to one. Baseline expectations are **619 main** and **46 legacy** passes before new Phase 2E tests; only actual new logs may establish release results.

No production merge, collector activation, hosted dashboard test or new regression result is implied by the preparation evidence. A collector rollout must use a separate minimal branch from current main; merging the Phase 2A–2D research stack would exceed the user's authorization.

## Closing verification

`evidence/preservation/closing_v1.json` passed at 2026-12-18T00:06:28Z after a fresh six-ref fetch. All 325 frozen entries, 25 ledger paths and 3,863 inherited files remained preserved; all 1,475 explicit artifact references across 1,128 files validated. Main advanced concurrently to `b64b02f255d663b4dff39f692efecf5af291fce7`: original immutable records remained intact, including 32 additional legitimate NFL receipts/ledger rows during this phase. No complete-tree rollback was used. Actual final regression: 703 main and 46 legacy passes. Publication checks additionally compare all review changes against the Phase 2D parent; only new Phase 2E paths are permitted.
