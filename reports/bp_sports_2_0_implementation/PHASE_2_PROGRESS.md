# Phase 2 progress

## Checkpoint 0 — authorized research setup
- User request: ../bp_sports_2_0_phase2/PHASE_2_REQUEST.md. Production promotion, new shadow activation, merges and Phase3 are not authorized.
- Isolated worktree /workspace/bp-2-phase2, branch research/bp-sports-2-phase2, main base505196a7d26aa1e5a1293d6ef03d814fb95a7394.
- Pinned six branch revisions and preservation baseline under ../bp_sports_2_0_phase2/evidence/. Existing frozen artifacts, ledgers, published research and production source must remain unchanged.
- Reviewed Phase1 handoff/deployment and audit performance/confidence/flip/roadmap; reuse prior data, no repeated system audit.
- Independent sport research and calibration/revision analysis will run in disjoint new directories; root integrates. No paid services, no production workflow activation.
- Compute: existing CPU Python environment; limit per-process threads and finite searches. No Apple Silicon device is present in this Linux Cloud environment.
- Resume: read request, research protocol and pinned_refs.json, inspect git status and active agents; never rerun published experiments or open a reserved holdout for tuning.

## Checkpoint 1 — pinned baseline and research protocol
- Six pinned branch SHAs and325protected-artifact baseline captured; all original files remain untouched. Canonical updated prospective baseline output evidence/updated_baselines_v2 uses the snapshot clock (v1 retained, superseded for cutoff mismatch).
- Updated graded: NFL96/142=67.61%; CFB346/504=68.65%; NBA238/368=64.67%; NHL291/501=58.08%; CBB1356/1890=71.75%. Original Dec14 audit snapshot retained separately. These are outcomes added over time, not model improvement.
- Protocol registered finite candidates, chronological splits, train-only transformations, coverage/score/uncertainty qualification, and exposed-data restrictions before experiments. Hardware3CPUx86_64; no Apple GPU. Optional unavailable boosting packages are not installed into production.
- Important blocker: prior historical holdouts were exposed in earlier research/audit. Every final historical number remains a reused diagnostic. Untouched future prospective evidence is unopened and unavailable; no shadow activation authorized.

## Checkpoint 2 — NHL finite research
- Canonical NHL v3:9781official cached games,10variants incl Elo/logistic/special-team ablations/boost/RF/guard/Platt. Earlier v1/v2 implementation failures retained.
- Validation2624 selected Platt60.06%,Brier.23401; reused2025–26 diagnostic1312 only54.42%,Brier.25038,logloss.69430. Failed generalization, no qualifying candidate.
- Missing PP/PK/recent/extreme feature loss invokes fitted team fallback. Source publication/goalie/xG receipts remain insufficient.25rowfeature inventory, independent artifacts/config/hash/predictions and4guard tests.

## Checkpoint 3 — NBA and CBB
- Canonical basketballrun_v2 preserves v1 and corrects identity/clock/uncertainty serialization without retuning. Eight trained families total plus Platt and missingness studies.
- NBA49diagnostic selected61.22% vs57.14%frozen but raw Brier worsens; CBB224diagnostic78.13% vs80.36%frozen, Brier worsens. Both accuracy intervals include0. Six guard tests passed; no qualification.
- NBAavailability different capture times prevent causal injury claim; CBBpaired models remain mixed tradeoff. Source cohorts/feature inventory/exclusions retained.

## Checkpoint 4 — NFL and CFB
- Football canonicalv2 keeps firstv1 and documents tie rules/separate calibrator persistence, not retuning.
- NFL45observed-feature games (28train/3validation/14diagnostic); full/dropQB/dropEPA logistic all64.29% and worse proper scores vsfrozen.
- CFB2019–21train,2022calibrate,2023validation, exposed2024–25diagnostic1536games: recentQB+Platt71.09%/.1834/.5426 vs70.70%/.1844/.5437. Accuracy95%CI[-.492,+1.265]pp. No qualification; bowl/line/confirmed-starter receipts blocked. Three tests passed.

## Checkpoint 5 — calibration and revisions
-25calibrator attempts +20revision policies across fixed chronological splits. Canonicalcalibrationv2 retains initial timestamp-parser failure.
- NHLcalibration remains worse than50/50; CFBsmall uncertain gain; CBBselectedbeta fails later diagnostic; NFL/NBAraw retained. Revision no consistent proper-score/winner gain. Seven guard tests passed.
- No existing forecast, grade, model/spec/evaluation or published old research changed. All outputs remain isolated/unactivated.
- Remaining: consolidate cross-sport inventory/metrics/registry/promotion gates; final regression/preservation/reproducibility checks; share ZIP and review PR. Do not startPhase3 or activate a workflow. Resume using canonicalv2basketball,footballv2,NHLv3,calibrationv2; never rerun into existing output directories or tune exposed diagnostics.
