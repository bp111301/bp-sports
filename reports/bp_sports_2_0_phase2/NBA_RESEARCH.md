# NBA Phase2 research

Status: completed targeted captured-feature experiments; **no candidate qualifies for production or automatic shadow activation**. Unique model identifier `NBA_P2_CAPTURED_20261216_V2`. All final figures below are reused retrospective diagnostics, not new prospective performance or a previously untouched final holdout.

## Dataset and temporal controls

Pinned source `b4c88b3b2f7036d426890d1d2cf7e6ffd6d584c1` / `data/nba/prospective/predictions.jsonl`. Inputs are saved pregame feature vectors, not newly reconstructed final-season statistics. Outcome joins use saved confirmed results. Captures at/after verified start, invalid ordered identity and known CBB review IDs401920567/401929280 are excluded. Pending records remain reported in exclusions; no difficult game is removed for poor performance. Source publication timing cannot be independently reconstructed beyond retained receipts.

Frozen date cuts before fitting: ['2026-11-18', '2026-11-29', '2026-12-07']; train/calibration/validation/diagnostic use disjoint whole dates and game IDs. Existing published audit inspected aggregate outcomes, so none of these older games are claimed as genuinely untouched evidence. A future prospective lock remains necessary.

## Finite attempts and held diagnostic

Regularized full logistic, Elo/home logistic, logistic excluding rest/B2B, bounded70-iteration7-leaf boosting. Train-only imputation/scaling; independent chronological Platt calibration. Candidate chosen only by validation Brier, then diagnostic opened once; no diagnostic retuning. No expensive search or new dependencies.

| Model | N | Accuracy | Brier | Log loss |
| --- | ---: | ---: | ---: | ---: |
| frozen | 49 | 57.14% | 0.2415 | 0.6812 |
| always_home | 49 | 46.94% | 0.5306 | 14.6614 |
| coin | 49 | 46.94% | 0.2500 | 0.6931 |
| elo_fixed | 49 | 57.14% | 0.2543 | 0.7130 |
| logistic_elo | 49 | 61.22% | 0.2472 | 0.6937 |
| logistic_elo_platt | 49 | 59.18% | 0.2406 | 0.6743 |
| paired_control | 29 | 55.17% | 0.2445 | 0.6907 |
| existing_challenger | 29 | 62.07% | 0.2346 | 0.6655 |

The coin row uses deterministic home tie-breaking for its accuracy; its appropriate probability benchmarks are Brier0.25/log loss0.6931, not claimed random winner accuracy. Elo/home65-point offset is fixed in advance, not estimated on evaluation labels. Always-home probabilities are deterministic and numerical log loss uses1e-12 clipping.

Eight total NBA/CBB attempts retained; validation failures and feature lists are in results.json. No market benchmark: contemporaneous archived betting odds unavailable. Historical season-level reserved evaluations from earlier research remain unchanged; this targeted experiment does not add a newly independent season holdout.

## Missingness and availability

Feature ablation drops rest/B2B before fitting; missing-family probes replace inputs with NaN through the training-fitted imputer. Probe results are diagnostics, **not a qualified live fallback**. NBA selected Elo-only ignores efficiency/rest probes, so zero response means those columns were unused, not proven broad robustness. CBB imputed efficiency probe shifts probability by up to0.301, rest by0.123: fallback needs separate validation.

Existing challenger comparison uses archived same-game controls. NBA availability candidate captures occur later than team-only controls; this is a descriptive policy comparison at different timestamps, not an equal-cutoff causal injury experiment. Potential double counting of absences in team ratings, replacement impact and availability probability assumptions remain unisolated; no final lineup is substituted. CBB unknown roster context persists and is not converted into known returns. Conference/neutral/strength strata require larger provenance-complete cohorts before inference.

## Decision and next evidence

NBA accuracy-only lift is uncertain and raw proper scores do not improve; CBB new refits underperform frozen control on the diagnostic. Existing NBA availability can outperform on a small later subset; existing CBB challenger trades worse accuracy/Brier for better log loss there. Neither establishes stable overall superiority. No70% NBA/76% CBB target achievement is claimed from these subsets.

Paired accuracy uncertainty uses1000 day-block bootstrap samples (seed20261216); intervals apply to selected **raw** candidate minus frozen on full diagnostic, not the smaller existing-challenger cohort; machine-readable intervals are scoped separately under `uncertainty`. NBA95% interval[-3.125,+16.131]percentage points; CBB[-6.061,+1.087]. Both include zero. Small day-cluster counts and repeated teams limit inference.

Future work: larger earlier-season development cohorts with publication-vintage evidence; embargoed player impact and equivalent-cutoff injury snapshots; independent future prospective capture after explicit approval. Do not overwrite or activate existing candidates.

Artifacts: `research/phase2_20261216/basketball/run_v2/` contains source/artifact SHA256 manifest, locked protocol/IDs, independent joblib bundle, raw/calibrated predictions, calibration buckets and all attempt results. CPU training per family was under0.05seconds, threads1; no Apple acceleration or paid service used.

## Correctness revalidation v2

Canonical runner `basketball/run.py` now writes scoped uncertainty directly. V1 outputs remain unchanged with a version-transition annotation; v2 is a new same-configuration correctness replay, not another tuning attempt. All comparison metrics, splits and intervals are identical. CBB pairs are explicitly checked for equal ordered IDs, game IDs, start/capture timestamps, outcomes and feature-state time; capture must precede both saved and verified actual starts. NBA adjusted controls require matching ordered IDs and a pregame capture, while unequal capture times remain disclosed. Regression mutations cover kickoff equality, naive clocks, swapped IDs, changed game/start/capture and future feature state.

Conservative full pinned-source coverage is 368/381 (96.59%), including pending/unresolved rows in the denominator; accepted retrospective observations pass95% numerical coverage only, not qualification. Full exclusion reasons: {'pending_or_no_outcome': 13}. Every accepted observation is available to a chronological partition, including training; the diagnostic sample is not the coverage denominator. Pending games are not counted as losses or accuracy exclusions to boost a score. Feature provenance and untouched future evidence gates remain unsatisfied for promotion.

## Updated full archived availability comparison

Pinned current audit-compatible paired availability cohort256games: control165wins (64.45%), Brier.22034/logloss.63205; availability165wins (64.45%),.22045/.63228. That larger descriptive cohort shows no winner advantage and slightly worse probability scores; the29-game late diagnostic subset should not be presented alone as the overall result. Capture-time/provenance limitations still prevent causal player-adjustment attribution. Source: evidence/updated_baselines_v2/performance.json.
