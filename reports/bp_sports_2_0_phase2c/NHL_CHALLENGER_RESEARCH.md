# NHL team challenger research

The canonical v4 results show a small probability-loss signal for frozen shot-quality history and a larger evaluation-only goalie signal. Geometry/manpower alone failed. No candidate reaches the requested 65% development accuracy target, and none qualifies for shadow activation or production.

## Cohort and protocol

All 591 regular-season games in the Phase 2B complete UTC prefix are retained: October 4 through December 31, 2024, across 32 canonical teams. Counts include shootout-decided winners under official final scores; shootout events are excluded from shot features. Team predictions are home-win probabilities; there are no tied labels. Neutral-site games use the official schedule flag, without claiming independently verified historical arena affiliation.

The fixed split is 218 training games (through November 8), 89 validation games (November 10–22), 88 calibration games (November 24–December 5), and 174 development evaluation games (December 7 onward). Twenty-two games fall on guard days November 9, November 23 and December 6: they are not fitted or scored in the primary evaluation, but remain in the prediction ledger and feed later eligible histories. This explicit embargo is not a favorable-outcome exclusion. Training/selection/calibration data precedes the next block by a full UTC guard day.

Statistics exclude the whole target UTC day and the previous day. This ensures at least 24 hours between source **game-start events** and any target start; it does not invent completion/publication clocks. Prior scheduled dates determine rest/back-to-back under the explicitly reconstructed schedule-known assumption. Histories reset at the supplied season prefix. Model parameters are fixed, and no final-outcome optimization or search follows evaluation.

The transparent control is regularized logistic regression over daily delayed Elo, home-ice advantage (55 Elo, zero for provider-neutral), rest/back-to-back differences, shrunken trailing goal differential/win rate and observed-history counts. Elo K=20 is fixed; updates occur only after the source-day embargo. A separate fixed-Elo comparator is also reported. No matched same-cutoff frozen production forecasts were established for this cohort: this is a new research control, not a direct improvement claim over frozen NHL V1 or the original 58.76% prospective audit.

## Matched development results

| Fixed family | Wins/losses | Accuracy | Δ accuracy vs control | Brier | Log loss | Validation Brier |
|---|---:|---:|---:|---:|---:|---:|
| rating_control | 100/74 | 57.47% | +0.00 pp | 0.235346 | 0.663785 | 0.240862 |
| geometry_manpower | 95/79 | 54.60% | -2.87 pp | 0.247567 | 0.689210 | 0.271827 |
| shot_quality | 109/65 | 62.64% | +5.17 pp | 0.234929 | 0.663047 | 0.240518 |
| team_goalie | 105/69 | 60.34% | +2.87 pp | 0.230348 | 0.651605 | 0.241737 |
| elo_fixed | 100/74 | 57.47% | +0.00 pp | 0.239148 | 0.670574 | — |

The shot-quality family is the only advanced family that improved validation Brier (0.240862 → 0.240518) and preserved the direction in evaluation. Its evaluation Brier reduction is 0.000417; the paired UTC-week bootstrap 95% interval is [-0.002973, 0.005261], including zero. Accuracy improves by 5.17 percentage points, but the interval is conditional on only five exposed evaluation weeks and must not be treated as independent confirmation.

The team-goalie fallback uses earlier pooled team goalie saves/shots with 100 pseudo-shot shrinkage toward 90.5%, plus prior observed workload. No actual target starter or claimed projected distribution is used. Evaluation Brier improved by 0.004998, but validation Brier worsened (0.241737); it fails the predeclared retain rule. Preserve this exploratory result without selecting it from evaluation. Confirmed/projected individual-starter variants remain blocked by missing pre-cutoff announcements. Goalie rest/selection is not inferred from the postgame box.

Geometry/manpower uses earlier shot distance/angle/near-net distributions, even-strength shot counts, PP generation and PK shooting counts. These are counts, not per-minute PP/PK exposure rates; missing exposure duration limits interpretation. The family worsened both validation and evaluation Brier. Only one family improved validation, so the predeclared combined-fit rule did not permit a combined challenger in canonical v4. No broad search followed these failures.

## Calibration and robustness

| Family | Raw Brier | Platt Brier | Raw log loss | Platt log loss |
|---|---:|---:|---:|---:|
| rating_control | 0.235346 | 0.267527 | 0.663785 | 0.728570 |
| geometry_manpower | 0.247567 | 0.262141 | 0.689210 | 0.717740 |
| shot_quality | 0.234929 | 0.264699 | 0.663047 | 0.722761 |
| team_goalie | 0.230348 | 0.245824 | 0.651605 | 0.684754 |

Separate Platt calibration worsened every serious team model. Some small-block calibration fits reverse or greatly attenuate the probability ordering. These are retained failed calibration experiments, not repaired by percentage caps or by refitting on evaluation. Raw and calibrated probabilities, slopes/intercepts, ten-bin reliability, confidence bucket sizes and weekly stability are preserved. Raw shot-quality probability quality is not enough to establish reliable calibration.

![Raw and separately calibrated reliability](evidence/nhl/v4/reliability.svg)

Counterfactual tests independently remove PP, PK, geometry, goalie and all advanced inputs, with a Seattle-incident-style combined missing PP/PK/goalie case and a stale-source case. Train-only median imputation plus available training missing indicators keeps research probabilities finite; invalid/unknown canonical IDs are blocked. Median substitution is not a verified live uncertainty policy and can leave misleading confidence. Thus finite outputs alone do not pass Gate B. Robustness metrics and shifts are in `robustness.json`; no arbitrary probability cap was introduced.

Across all 591 rows, ordinary advanced differences are missing in 4.40% due to absent eligible early history; shot-quality history differences are missing in 18.27% because the estimator was not allowed to score early games. Missingness is 0.00% for shot-quality inputs on the declared evaluation block. Prediction coverage is 174/174 evaluation games via declared training imputation; source coverage is a separate quantity. No forecast record was written to production.

## Qualification and reproducibility

Gate A: retain the transparent control and frozen shot-quality candidate for constrained follow-up. Preserve all failed families and calibration outputs; do not expand the experiment budget to force a favorable result. Gate B: no NHL candidate proposed for activation, because live as-of feature construction, source rights/vintage, calibration and robust fallback remain unresolved. Gate C: none; independent prospective results are unavailable. Candidate specification JSON assigns versioned path-plus-hash identities and freezes all coefficients. Replaying the JSON bundles matches saved raw probabilities within 1e-12.

Canonical artifacts: `evidence/nhl/v4/{protocol,team_results,team_predictions,robustness,supplement,candidate_specifications,local_artifacts}.json` (predictions are `.csv`), individual bundle JSONs and the local Parquet table `/workspace/bp-phase2c-data/nhl/v4/pregame.parquet`. Numeric libraries ran with one thread. The complete local acquisition/research pass took approximately six seconds; per-fit and frozen inference timing are machine-recorded. All 14 deterministic NHL guards pass, including current-outcome independence, same-day/24-hour embargo, unknown IDs, goalie eligibility, missingness, write-once outputs and JSON bundle replay.

Run `nhl_research` only with fresh output version paths; it refuses existing directories. `nhl_supplement` replays trusted local outputs without fitting. Read `nhl_protocol_v3.json` and `v3/SUPERSEDED.json` before reuse; canonical run is v4. All prior partial/superseded results remain available. No production model, weight, historical prediction/evaluation, dependency or workflow was changed.
