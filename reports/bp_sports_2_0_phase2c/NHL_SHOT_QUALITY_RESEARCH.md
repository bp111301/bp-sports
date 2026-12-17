# NHL independent shot-quality research

Independent estimation was feasible for a restricted event target. It is a research estimate, not licensed commercial xG/GSAx, not an all-attempt model, and not proof of prospective winner improvement. Original historical publication and provider revision vintages remain unverified.

## Target and integrity

All 591 cached official NHL game payloads passed their Phase 2B SHA-256 and schedule orientation checks. No download was repeated. The cohort contains 48,372 non-shootout unblocked attempts (goal, shot-on-goal or missed-shot), including 3,237 goals, with legal attacking-net coordinates and both goalies present. We excluded 19,926 blocked attempts and 1,748 empty-net or ineligible manpower observations. Geometry/orientation missingness was zero in this accepted sample; exclusions are not treated as zeros.

Features use the same whitelist for successful and unsuccessful attempts: distance, angle, skater counts, period, shot type, prior-event elapsed time/location displacement, and a same-team prior-shot rebound proxy. Current score/SOG counters, goal-only fields, scorer totals, shooter/goalie identities and realized target-game team results are excluded. The proxy is not a verified rush label. Player position was not added because independent eligibility was not established.

## Frozen chronological experiment

Hypotheses and fixed configurations were written before fitting. Both estimators trained on 6,915 attempts dated before October 20, 2024. October 20 is a guard day. Separate Platt calibration uses October 21–30; October 31 is another guard. Evaluation uses 34,629 attempts from November 1 onward. These are exposed historical development outcomes, not an untouched holdout. All preprocessing is train-only. The nonlinear alternative is a bounded 80-iteration, seven-leaf histogram gradient booster; no parameter search was conducted.

| Estimator | Evaluation Brier | Log loss | ECE | Calibrated Brier | Calibrated log loss |
|---|---:|---:|---:|---:|---:|
| Training goal-rate constant | 0.061625 | 0.243197 | 0.004326 | — | — |
| shot_logistic | 0.058439 | 0.217262 | 0.006348 | 0.058442 | 0.217166 |
| shot_nonlinear | 0.057333 | 0.213090 | 0.006161 | 0.057248 | 0.212509 |

Both models improved conditional shot probability losses over the constant. The nonlinear model performed better on those losses, but this result did not trigger a new team experiment or a retrospective estimator substitution. The predeclared logistic model alone supplies team histories. Shot “accuracy” is dominated by the non-goal class (the constant correctly labels roughly 93% of attempts as non-goals); it is not a game-winner accuracy result. Generic JSON reliability fields named `home_win_rate` mean observed **goal rate** in this shot context.

Game-cluster bootstrap intervals for loss reductions, calibration coefficients, reliability bins and sample sizes are recorded in `evidence/nhl/v4/{shot_results,supplement}.json`. Clustering by game does not eliminate repeated-shooter/team or source-vintage dependence. No prospective claim follows from these intervals.

## Time-safe team aggregation

The logistic estimator was frozen using only pre-October-20 outcomes. It scores attempts from October 21 onward; earlier attempts remain missing. Its estimates are summed only for completed earlier games, and each team prediction excludes the target UTC day and the entire previous UTC day. No later estimator is applied backward to earlier histories. Team models keep missingness explicit and fit imputation/scaling on training rows only. This supports a reproducible constrained hypothesis; it does not establish original historical availability.

## Artifacts and limitations

Canonical outputs: `evidence/nhl/v4/shot_results.json`, `source_validation.json`, `shot_logistic_weights.json`, `local_artifacts.json` and `supplement.json`. Bulk shot tables and trusted locally serialized estimators remain outside Git at `/workspace/bp-phase2c-data/nhl/v4`. Do not deserialize arbitrary external pickles. Independent JSON logistic weights are shareable compact reproducibility artifacts.

The first partial run failed on a pandas bootstrap type operation; the second failed on Series-to-array calibration handling. Their partial outputs and failure receipts are retained in v1/v2. Completed v3 was superseded after adding full guard days at learner-fit boundaries. The v4 rerun changes only chronology integrity, not searched hyperparameters; prior versions are not additional independent evidence. No old source, model or Phase 2B artifact was overwritten.

The estimator is a Gate A research artifact. It is not ready for shadow activation: live source receipts, historical/current source rights, inference feature replay and independent qualification remain unresolved. No licensed expected-goals model, goals-saved-above-expected statistic or confirmed-goalie announcement archive was acquired.
