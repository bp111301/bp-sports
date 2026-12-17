# Confidence calibration

Separate chronological calibration blocks fitted fixed regularized Platt transformations. Raw probabilities and calibration parameters are preserved independently. Calibration is not selected from evaluation performance and cannot repair invalid inputs. Isotonic/beta searches were not justified by these constrained samples.

| Sport | Raw Brier | Calibrated Brier | Raw log loss | Calibrated log loss |
|---|---:|---:|---:|---:|
| NHL | 0.23493 | 0.26470 | 0.66305 | 0.72276 |
| NBA | 0.21547 | 0.21497 | 0.61894 | 0.61843 |
| NFL | 0.21188 | 0.21113 | 0.61428 | 0.61292 |
| CFB | 0.20779 | 0.20720 | 0.60669 | 0.60348 |
| CBB | 0.23222 | 0.21761 | 0.65710 | 0.62319 |

These are the same representative families as BASELINE_COMPARISON; NBA pools both nonoverlapping evaluation folds. All variants, controls, calibration slope/intercept diagnostics, ECE definitions, confidence bucket counts and weekly paired intervals remain in sport JSON. ECE differs across source reports (probability versus winner-confidence bins), so values are not ranked as a common metric. Evaluation-fitted slope/intercept are descriptive diagnostics only, never applied transformations.

NHL Platt calibration was harmful for every team model, including shot-quality accuracy falling to 39.08%; retain the failure and raw model rather than deploy the transformation. NBA calibration helps some older results but harms later probability quality. CFB's separate control/counts factorial fails to show QB proper-score value beyond calibration. CBB calibration improves some raw score biases but does not make its preselected opponent model a qualified winner. Small, shifting calibration windows remain a risk.

![Reliability](figures/reliability.png)

Standalone figure: figures/reliability.pdf. Exact ten-bin counts and observed rates: evidence/consolidated_v1/reliability_bins_v1.json. Curves contain noisy small bins and no cluster-adjusted error bars; paired intervals are in the numerical reports. These are development reliability curves, not prospective validation.
