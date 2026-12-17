# CBB advanced efficiency research

The January-selected opponent-adjusted candidate did not improve the later development cohort. Its raw accuracy was **60.86%**, compared with **67.54%** for the matched Elo control. The four-factor model produced a useful probability-quality signal, but it was not the predeclared selection winner and its calibrated paired intervals include no improvement. No CBB model is proposed for immediate shadow activation or production promotion.

## Data and evidence level

The source is the unchanged Phase 2B `fullseason_v2/team_boxes_validated.parquet`: 12,480 reciprocal team rows, 6,240 games, 717 provider team identifiers, provider season 2024 (November 2023–April 2024). The input hash was checked against the retained Phase 2B manifest before fitting. This is a mixed provider universe, **not 717 verified Division I programs** or proof of a complete NCAA schedule. Low-coverage opponents remain included, with missing history reported. There were no tied scores and no excluded games. The two unresolved orientation incident IDs do not occur in this older cohort; neither quarantine was cleared.

Historical publication clocks and source revision vintages are unavailable. All outcomes are considered exposed development data. Results are **Level 2 constrained chronological development**, using the explicit assumption that completed earlier source games were available after an embargo; they are not formal historical point-in-time qualification or prospective evidence.

The target cutoff is the start of the UTC game day. Both the target UTC date and the preceding UTC date are embargoed, so every contributing source event is at least 24 hours old at cutoff. Updates are batched by whole date, and each day's opponent states are read before that day's updates. Current target-game points, participants, box statistics and future opponents never enter the features.

## Predeclared experiment limits

`evidence/cbb/protocol_v1.json` was written before fitting. Five fixed models were tested, with no parameter search or outcome-driven extension:

1. **Elo:** fixed K=20, scale=400, nominal home offset=50 for rating updates; a regularized logistic mapping of the prior Elo difference.
2. **Efficiency:** prior offensive and defensive efficiency, history difference and minimum history; fixed 500-possession prior at 100 points per 100 possessions.
3. **Opponent-adjusted:** offense is corrected by the opponent's earlier defensive efficiency relative to 100; defense by the opponent's earlier offense. Cumulative residual estimates are shrunk by the same fixed prior. This is a chronological single-pass adjustment, not an end-of-season iterative rating.
4. **No shrinkage:** removes the population prior from the opponent-adjusted feature estimate. It tests whether unstable early estimates damage performance.
5. **Four factors:** efficiency plus earlier effective field-goal percentage, turnover rate, offensive rebound rate and free-throw-attempt rate.

Possessions are estimated as FGA−OREB+TOV+0.475×FTA. eFG=(FGM+0.5×3PM)/FGA; turnover rate=TOV/estimated possessions; offensive rebound rate=OREB/(OREB+opponent DREB); free-throw rate=FTA/FGA. No invalid denominator is silently changed to zero. Unknown rate histories stay missing and receive training-only median imputation with missingness indicators. Counts expose the use of population priors. Limited samples are not causal player-impact estimates.

Training contains **2,631 games through December 31, 2023**. Separate January calibration contains **1,366 games**. The one-time February 1–April 9 development evaluation contains **2,243 games**. The scaler, imputer and logistic coefficients are fitted only on training. A separate regularized Platt model is fitted only on January predictions. The predeclared selection rule uses **raw January Brier score**; it selected `opponent_adjusted` (0.202989), narrowly ahead of efficiency (0.203389). Evaluation outcomes were not used to switch the selection to a different model.

## Matched development results

All rows below evaluate the identical 2,243 games, with 100% research prediction coverage. Wins/losses count correct/incorrect winner picks.

| Model | Correct / incorrect | Raw accuracy | Raw Brier | Raw log loss | Calibrated accuracy | Calibrated Brier | Calibrated log loss |
|---|---:|---:|---:|---:|---:|---:|---:|
| Elo control | 1,515 / 728 | 67.54% | 0.226463 | 0.673511 | 66.34% | 0.210254 | 0.606999 |
| Efficiency | 1,393 / 850 | 62.10% | 0.227663 | 0.646337 | 64.60% | 0.219259 | 0.627163 |
| Opponent-adjusted, selected | 1,365 / 878 | 60.86% | 0.232223 | 0.657100 | 64.24% | 0.217606 | 0.623191 |
| No shrinkage | 1,153 / 1,090 | 51.40% | 0.253809 | 0.701126 | 52.21% | 0.272250 | 0.749108 |
| Four factors, not selected | 1,474 / 769 | 65.72% | 0.215924 | 0.619565 | 67.77% | 0.205290 | 0.594229 |

The selected raw opponent-adjusted model is **6.69 percentage points worse than Elo**; its paired 95% interval is [−10.16, −3.44] points. Its Brier delta is +0.005760, interval [−0.009814, +0.018626]; its log-loss delta is −0.016411, interval [−0.066867, +0.016431]. After separate calibration, its accuracy delta versus calibrated Elo is −2.10 points, interval [−4.78, +0.25]; Brier delta +0.007352, interval [−0.001709, +0.015202]. Thus the opponent-adjustment hypothesis did not demonstrate incremental value.

The four-factor raw model has an accuracy delta of −1.83 points versus raw Elo, interval [−4.20, +0.87]. Its Brier delta is −0.010538, interval [−0.020818, −0.003035], and log-loss delta −0.053946, interval [−0.092013, −0.030570]. However, the calibrated comparison against calibrated Elo is weaker: accuracy +1.43 points [−0.38, +3.36], Brier −0.004964 [−0.010905, +0.001378], and log loss −0.012770 [−0.027303, +0.001364]. This remains an exploratory research lead, not evidence that it beat the existing production model or challenger.

Intervals use 1,000 paired UTC-week block bootstrap samples across 11 evaluation weeks. Week blocks partially address serial dependence and repeated teams. They do not fully account for team clustering, model-selection uncertainty, multiple comparisons or source vintage. A few late postseason games cannot establish tournament reliability. No unopened independent holdout result is available.

## Calibration, uncertainty and robustness

All raw and calibrated metrics, diagnostic calibration slopes/intercepts, reliability bins and confidence buckets are in `v2/summary.json`. The calibration slope/intercept estimated on evaluation are diagnostics only and are not applied to predictions. Raw Elo has ECE 0.1274 and slope 0.5279, consistent with overconfidence in this development cohort. January Platt calibration reduces its Brier and ECE (to 0.0624) but reduces winner accuracy. Four-factor ECE falls from 0.1055 to 0.0376 after calibration. No-shrinkage calibration makes both proper scores worse, which is retained as a failed experiment.

No-history for at least one side occurs in **8.11%** of all games and **1/2,243 evaluation games**. Initial rate histories remain missing rather than being invented; default prior values are explicit model assumptions. Temporal, provider game-type, close/wide Elo-gap and history strata are in `v2/strata.json`, with sample sizes and reliability results. Provider season type is not an independently verified tournament label.

`v2/robustness.json` tests all-feature loss and removal of the fitted nominal-home intercept. All-feature loss produces an uninformative constant prediction and **60.41%** winner accuracy; it must never be silently served as an ordinary model output. Removing the nominal-home intercept drops selected-model accuracy to **42.98%**, demonstrating dependence on source side assignment and making venue uncertainty operationally important. These tests do not repair missingness by clipping probabilities. The research `guarded_predict` fails closed with an actionable reason when identities are invalid/unverified, required source data is unavailable/stale, or freshness is unknown. Natural no-history states are distinct from a source outage.

The 6,240-game archive contains home/away **side labels but no neutral-site field**. The separately reviewed 500-event sample concerns other dates. It cannot establish true-neutral classifications for this cohort. All strict venue classes here remain unknown. The zero-intercept scenario is a sensitivity test, not a true-neutral model. Independent historical affiliations are still necessary. Phase 2B's finding that all 312 frozen provider-neutral rows already had zero stored home advantage remains unchanged; this experiment does not blame that field for the old neutral regression.

## Comparators, artifacts and gates

The existing frozen CBB model and challenger are preserved. Matched historical forecasts at the same games and cutoffs were not established for this archive. The prior 74.60% challenger versus 74.18% control result on 1,890 other paired games is context only; it is not a head-to-head comparator for the percentages above. Prior-season strength, returning production, conference shrinkage and roster continuity are blocked by unverified/unacquired earlier-season membership and roster evidence. No feature was fabricated to fill them.

The frozen research JSON specifications contain columns, imputation statistics, indicators, scaler, logistic weights, separate calibration coefficients and source/protocol hashes. Complete game-level evaluation probabilities and labels are in `v2/evaluation_predictions.csv`; local derived features and rating state stay outside Git at `/workspace/bp-phase2c-data/cbb/v2`. The manifest records each hash. This rating state deliberately retains embargoed final dates as pending, rather than pretending all outcomes are usable at its recorded cutoff.

The selected model fitted in about 0.0049 seconds and evaluated in approximately 0.00052 ms per game in a local batch. Four-factor fitting took about 0.0051 seconds, inference 0.00066 ms/game. These are local scientific CPU timings, not a serving latency guarantee. Feature construction and every model timing are in the summary. Numeric threads were limited to one.

- **Gate A:** artifacts qualify as reproducible, constrained research evidence. Retain four-factor probability quality as a targeted hypothesis; retain negative opponent-adjustment/no-shrinkage results and stop this fixed experiment family. This is not a reason to repeat a broad tournament.
- **Gate B:** no model is currently proposed as operationally ready. Required live full-box coverage, fresh source parity, identity/version receipts, venue assumptions and licensed usage are not yet verified for this exact pipeline. The selected candidate's development performance and venue fragility are insufficient. A separately approved, source-only parity pilot would be needed before reconsidering shadow eligibility; historical Category B alone is not the blocker.
- **Gate C:** unavailable independent prospective results, no promotion approval, and unresolved operational evidence. No production promotion or scheduled workflow is activated.

## Reproduction and retained failures

Run with the existing isolated scientific environment and one numeric thread: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /tmp/bp-audit-venv/bin/python -m research.phase2c_20261217.cbb`. Output directories refuse overwrite; choose a new explicit version before a deliberate rerun. The current canonical physical output is **`evidence/cbb/v2`**. Its logical experiment/spec version remains `cbb-2c-20261217-v1` because hypotheses, data and fits did not change.

The first attempt stopped after fitting, before comparison results could be read, because the bootstrap helper accepted a DatetimeIndex but received a pandas Series. Original `v1` specs and `failed_run.json` are retained. The corrected helper normalizes Series to DatetimeIndex; a regression test covers it. The complete second attempt preserves the same declared protocol. An initial syntax error was fixed before any fit. Eight pandas dtype FutureWarnings during the stress matrix construction are nonblocking and documented; explicit float construction in the current source avoids them on a future versioned run, without changing these predictions. Guard-wrapper additions after fitting affect operational refusal only and do not change any recorded experimental coefficients or probabilities.

Ten deterministic CBB tests cover full previous-day embargo, target/future and same-day leakage, unknown venues, pair/identity/clock conflicts, duplicate rejection, train-only preprocessing/serialized prediction parity, immutable writes, Series bootstrap cutoffs, and provenance fail-closed behavior. Root regression and preservation results are documented separately.
