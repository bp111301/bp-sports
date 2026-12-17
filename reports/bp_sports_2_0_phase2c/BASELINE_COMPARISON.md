# Matched development comparisons

| Sport / frozen reference | Original prospective | Matched research control | Representative raw challenger | Development accuracy | Paired gain (95% interval) | Brier | Log loss | N / coverage | Eligibility / qualification |
|---|---:|---:|---|---:|---|---:|---:|---|---|
| NHL / NHL reference control | 58.76% | 57.47% | shot_quality | 62.64% | +5.17pp [+1.94, +6.67] | 0.23493 | 0.66305 | 174 / 100.00% | constrained development; audit retained; no shadow |
| NBA / NBA displayed primary | 64.79% | 65.68% | NBA-B_pooled2024_2025 | 65.43% | -0.24pp [-1.17, +0.64] | 0.21547 | 0.61894 | 2462 / 100.00% | constrained development; audit retained; no shadow |
| NFL / NFL V4 | 67.38% | 74.44% | qb_counts | 68.89% | -5.56pp [-18.61, +4.44] | 0.21188 | 0.61428 | 90 / 100.00% | constrained development; audit retained; no shadow |
| CFB / CFB V1 | 68.65% | 67.76% | qb_counts | 69.74% | +1.97pp [-1.52, +5.58] | 0.20779 | 0.60669 | 152 / 100.00% | constrained development; audit retained; no shadow |
| CBB / CBB V1 / existing challenger retained | 71.44% | 67.54% | opponent_adjusted | 60.86% | -6.69pp [-10.16, -3.44] | 0.23222 | 0.65710 | 2243 / 100.00% | constrained development; audit retained; no shadow |

These are representative predeclared feature-family comparisons, not five winning selections. NHL shot quality was the sole advanced family with better validation Brier. CBB opponent adjustment was selected on January raw Brier before evaluation; four factors was not. NFL/CFB QB counts show the requested isolated hypothesis, including failures. NBA pools the same fixed profile hypothesis across both evaluation seasons; neither season is hidden. Original prospective percentages are context, not matched frozen forecasts. Same-cutoff frozen forecasts were not established for these historical cohorts. No independent holdout exists.

All raw/calibrated variants, baseline proper scores and uncertainty are in evidence/consolidated_v1/model_comparisons.json. Coverage is within each declared evaluation scope, not all scheduled professional/college games or live production coverage.
