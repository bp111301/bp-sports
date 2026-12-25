# NHL Phase2 research — no qualifying model

Experiment: `NHL_P2_20261216_V1`, complete output `research/phase2_20261216/nhl/results/v3/`. All artifacts are offline research; no model deployed, no workflow activated.

## Sources, temporal protocol and limitations

Official cached summary/powerplay/penaltykill reports cover2018–19 through2025–26 (9781 paired completed regular-season games). Exact24source hashes and sizes are in source_manifest.json. Every pair checks home/road, same date, mirrored score, complementary winner, unique team-game identity. Shootout winner receives the official extra deciding goal in normalized outcomes; rolling stats retain reported team values. No same-team same-date games exist, so shifted per-team windows and prior-result Elo/form enforce a full-day embargo.

Source publication receipts at original forecast time do not exist in this cached download. Features are conditionally reconstructible from earlier official results, **not prospectively witnessed**. Historical source correction/survivorship remains a risk. No xG/Corsi/Fenwick/high-danger/GSAx data or timestamped goalie/lineup receipts were verified. Those candidate families remain blocked; a goalie-aware model was not fabricated. No paid API or new download was used.

Train expands from2018–19, with calibration2022–23 then validation2023–24; second fold calibration2023–24 then validation2024–25. Imputation/scaling uses training only, Platt uses later calibration only. Candidate ranking uses pooled validation Brier then logloss. Two validation windows, finite10variants, one seed20261216, one CPU thread. Final2025–26 diagnostic was opened once after selection lock, but was already exposed in earlier research and is explicitly **not an untouched final holdout**. Genuine final validation requires future separately approved prospective data.

## Paired validation — historical development only

| Candidate | N | Accuracy | Brier | Log loss | ECE |
|---|---:|---:|---:|---:|---:|
| all_logistic | 2624 | 59.95% | 0.23426 | 0.66038 | 0.02510 |
| base_logistic | 2624 | 59.03% | 0.23652 | 0.66533 | 0.02042 |
| coin | 2624 | expected50%; tie-break not skill | 0.25000 | 0.69315 | 0.05183 |
| elo | 2624 | 58.84% | 0.23911 | 0.67114 | 0.02968 |
| guarded_logistic | 2624 | 59.95% | 0.23428 | 0.66042 | 0.02433 |
| hist_gradient_boost | 2624 | 59.11% | 0.23636 | 0.66493 | 0.02384 |
| home | 2624 | 55.18% | 0.44817 | 16.15371 | 0.44817 |
| no_special_teams | 2624 | 59.57% | 0.23452 | 0.66091 | 0.02760 |
| platt_all_logistic | 2624 | 60.06% | 0.23401 | 0.65996 | 0.02150 |
| random_forest | 2624 | 58.31% | 0.23738 | 0.66728 | 0.02216 |

The archived frozen production probabilities are not available for this identical historical game/timestamp cohort in a compatible verified recomputation. `base_logistic` is a newly fit research control, **not the frozen production forecast**. The original audit58.76%/.2729/.9404 describes a different prospective cohort and cannot be subtracted from this table. Always-home is deterministic p1 and therefore has harsh proper scores; coin has expected50% selection accuracy, not the implementation tie-break rate.

## Reused diagnostic and statistical uncertainty

Selected `platt_all_logistic`: N1312,54.42% accuracy, Brier.250384, logloss.694295, ECE.05199. Simple logistic control53.58%,.248833,.690997. Selected-minus-control accuracy +0.838pp, date-block bootstrap95% CI[-1.431,+2.899]pp; Brier change+.001552 CI[-.001074,+.004258].1000date-block resamples, same IDs/order; team/repeated-match dependencies beyond date blocks remain. Both selected proper scores fail the stated<.25/<.6931 goal. No65% claim is supported.

Validation gains do not generalize to the reused diagnostic. Tree/RF complexity did not beat the selected linear model in validation. Removing special-team features slightly worsened validation pooled Brier but reduced dependence on uncertain rate availability; this small ablation is not evidence of durable advanced-feature value. No ensemble was created because complementary out-of-sample value was not demonstrated. Separate chronological Platt improved validation modestly but failed the later diagnostic.

## Missingness and incident tests

Synthetic feature-loss studies run on identical2024–25 validation games. The guarded full model uses the independently fitted base-feature fallback when advanced values are missing/nonfinite/extreme (>10000 in the stress harness). It does not cap the old model probabilities or rewrite any saved estimates. Train-only median imputation is explicit in offline models; guarded fallback is separately measured, not a claim that arbitrary values are trustworthy.

| Incident | Fallback games | Maximum probability change | Finite | Brier |
|---|---:|---:|---|---:|
| missing_power_play | 1312 | 0.2248 | True | 0.23724 |
| missing_penalty_kill | 1312 | 0.2248 | True | 0.23724 |
| missing_recent | 1312 | 0.2248 | True | 0.23724 |
| seattle_pp_incident | 1312 | 0.2248 | True | 0.23724 |
| extreme_features | 1312 | 0.2248 | True | 0.23724 |

The Seattle PP-missing incident is reproduced as loss of the PP feature family, not falsely described as recovery of its original unavailable source snapshot. Invalid/same team identity is rejected by tested validation. Unknown goalie/stale/partial-source cases remain *required blocked serving contracts*; no production serving implementation is activated here. Team-only fallback makes no claim to use goalie information. Unknown original provenance still prevents live qualification.

Four focused tests pass: invalid identities; entirely missing/absurd advanced family invokes fallback without empty full-inference call; absent schema blocks; perturbing a current outcome cannot change its own pregame features. Per-feature missingness, source/time semantics and live reproducibility limits are recorded in `reports/bp_sports_2_0_phase2/evidence/nhl/feature_inventory.json`.

## Attempts, runtime, artifacts and decision

Five fitted families ×two chronological folds cost 0.85 measured CPU training seconds, excluding feature preparation/bootstrap. Per-family training/inference costs in attempts.json. Python/sklearn/numpy/pandas versions and code SHA256 in evidence/nhl/code_runtime_receipt.json. Dependencies isolated in the existing research venv, not installed in production.

Failed implementation attempts were retained: v1 empty validated-subset inference, v2 duplicate metrics-key serialization. Both stopped before candidate selection/diagnostic opening. v3 fixes both, with original failed directories preserved; no published old research file was overwritten. v3 source/config/prediction/model hashes are in artifact_manifest.json; results include per-season metrics, probabilities, full-source cohort size and no identity exclusions. All cached source pairs retained; full validation coverage is100% conditional on supplied official cached cohort. This does not establish coverage of absent/missing-source games.

**Decision: no candidate qualifies for shadow activation or promotion.** Reserve future prospective data after validating archived source publication timing, collect verified xG/goalie opportunities, retain simple rating/logistic baselines, and do not tune further against the exposed2025–26 diagnostic. Existing prospectively collected confidence/goalie challengers remain separate evidence; their proper-score improvement does not prove this newly fit model wins.

Future bundle/shadow configuration must pin required source clocks, canonical IDs, uncertainty/fallback status, model dependencies and immutable forecast capture. Any activation requires owner approval. Frozen weights/specifications/evaluations, original ledgers and prior research remain unchanged.
