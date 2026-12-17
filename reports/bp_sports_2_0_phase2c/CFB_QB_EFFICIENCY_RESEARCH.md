# CFB quarterback and efficiency research

Quarterback profiles increased winner accuracy in this development block but worsened Brier score and log loss. They do not establish improvement beyond calibration. A small opponent-adjustment signal remains a research hypothesis, with broad uncertainty. Frozen CFB V1 and its regular-season scope remain unchanged.

## Scope, clocks and preservation

Phase 2B contains 764 provider-labeled FBS-versus-FBS targets: 753 regular and 11 playoff. This study declares regular-season scope before fitting and excludes all 11 playoffs. Of 753 regular targets, App State–Liberty game 401640992 is provider-canceled and recorded 0–0; it is unevaluable, not a model loss or silently omitted hard game. The 752 completed regular games split into 402 training (August 24–October 19), 198 calibration (October 20–November 16) and 152 development evaluation games (November 17–December 14). Evaluation coverage is 152/152 eligible completed targets. Provider classification is not an independent historical division-membership audit.

The Indiana/UCLA incident 401869534 is not present in this 2024 target cohort and remains quarantined; its feature ownership has not been cleared. No bowl prediction or postseason model was activated. No individual QB identity is fabricated from passer names. The raw source's 2,951 passer rows, including legitimate zero-attempt sack-only records, remain unchanged.

Features exclude the target game and all later games. The new aware schedule aligns ordered source IDs; source feature histories are at least 117 hours older than targets. Evaluation rating histories are at least five calendar days old. NFL date-only calendar labels are treated separately. These are source-event reconstruction lags; historical publication/arrival and EPA/CPOE model-training vintages remain unverified. Pure counts/rating experiments are constrained Level 2, while retrospective EPA/CPOE is Level 1 exploratory. No independent holdout or prospective result is available.

## Finite hypotheses and model

`football/protocol_v1.json` declared fixed experiments before fitting. The research control uses chronological Elo (K=32, home advantage 65 points), prior shrunk margin, observed rest and history counts. Ratings use the cached aware full schedule (including provider non-FBS games where source identities/results are present), initialized equally; no end-of-season rankings, talent labels, season aggregate statistics or actual target participants enter features. At each UTC day, all features are produced before any completed result that day updates histories.

The QB-count ablation adds team-level prior-three-game completions, attempts and sacks per observed game, completion/sack rates and prior game count. The advanced ablation adds prior team EPA/dropback and CPOE. The opponent-adjustment hypothesis adds a transparent prior-five-game margin plus pregame opponent Elo/25 proxy, shrunk by three population pseudo-games. It is a chronological opponent-strength proxy, not a validated commercial adjusted efficiency rating.

One regularized logistic model C=0.25 is fit per declared family. Median imputation, missingness indicators and scaling are fitted on training only. Each optional Platt transform is fitted on the separate 198-game calibration block. There is no hyperparameter tournament and no evaluation-driven refit.

## Matched results, including the calibration factorial

| Experiment | Correct / 152 | Accuracy | Brier | Log loss |
|---|---:|---:|---:|---:|
| Raw research control | 103 | 67.76% | 0.20445 | 0.59866 |
| Control + calibration | 107 | 70.39% | 0.20453 | 0.59687 |
| QB counts, raw | 106 | 69.74% | 0.20779 | 0.60669 |
| QB counts + calibration | 105 | 69.08% | 0.20720 | 0.60348 |
| EPA/CPOE, raw exploratory | 109 | 71.71% | 0.20717 | 0.60806 |
| EPA/CPOE + calibration | 108 | 71.05% | 0.20657 | 0.60368 |
| Opponent-adjusted proxy, raw | 105 | 69.08% | 0.20404 | 0.59745 |
| Opponent-adjusted proxy + calibration | 106 | 69.74% | 0.20424 | 0.59617 |

Raw QB counts improve accuracy by 1.97 percentage points, with paired UTC-week bootstrap interval −1.52 to +5.58 points, while probability metrics worsen. Raw EPA/CPOE accuracy improves by 3.95 points (interval +1.22 to +6.32), but Brier worsens by 0.00272 and log loss by 0.00941. The small number of five week clusters, repeated teams, multiple exploratory comparisons and uncertain metric vintage rule out a formal superiority claim. An accuracy-only selection would conceal deterioration in probability quality.

The opponent proxy's paired Brier change is approximately −0.00040 and log-loss change −0.00121; its accuracy change is +1.32 points. Intervals and month blocks in the machine-readable results show the small, uncertain effect. This family meets the declared development retention rule (better raw Brier without worse log loss), but it does not qualify for shadow activation. The original 68.65% prospective CFB accuracy is a different cohort and is not directly compared to this table.

All raw/calibrated probabilities, reliability bins, confidence bucket counts, regularized calibration slope/intercept diagnostics, paired statistical intervals, feature missingness, coverage and training/inference times are in `evidence/football/run_v2/results.json`. Calibration diagnostics fitted on evaluation labels are descriptive only and are never applied to predictions.

## Integrity correction and operational limits

The first finite run incorrectly allowed canceled 0–0 source games into the full-schedule rating history as draws, although they were excluded from winner evaluation. That failure is preserved as `run_v1` with an annotation and its original source copy. Version 2 requires completed=true before any history/rating update. The same hypotheses, model settings, split dates and all unsuccessful results remain retained; this was an integrity correction, not a search for favorable scores. An initial v2 invocation refused to overwrite the v1 directory, as designed; the corrected independent output path was then used. Nothing in Phase 2A/2B or production changed.

All-advanced-family outages use the matched raw control. Separate bounded scenarios exercise stale/unknown age fallback, missingness and invalid identity blocking; these are not live production verification. Model bundles and calibrated probabilities replay exactly within 1e-12 tolerance. Historical roster/opt-out/coaching-transition inputs remain unavailable. Bowl feasibility has not changed.

## Qualification and next step

Gate A: retain the baseline and opponent-adjustment hypothesis for limited research, and preserve failed QB experiments for audit. Gate B: no candidate is currently eligible—live source/feature parity, original source clocks and metric vintage are unresolved. Gate C: no promotion is proposed. The next experiment should be a locked chronological opponent-efficiency hypothesis on independently verified additional data, not another calibration search on these exposed outcomes.

Reproduce from the fixed code/protocol and manifests under `research/phase2c_20261217/football` and `evidence/football/run_v2`. Derived feature tables remain outside Git at `/workspace/bp-phase2c-data/football/run_v2`. Existing version directories refuse overwrite. No workflow, dependency, frozen model, prediction ledger or historical evaluation was modified.
