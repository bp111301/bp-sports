# Phase 2C findings

The finite challenger research pass is complete. **No new candidate is recommended for shadow activation or production promotion yet.** Useful research instruments and limited hypotheses were retained; unfavorable experiments were preserved. No production model, historical forecast, evaluation or schedule changed.

| Sport / frozen reference | Original prospective | Matched research control | Representative raw challenger | Development accuracy | Paired gain (95% interval) | Brier | Log loss | N / coverage | Eligibility / qualification |
|---|---:|---:|---|---:|---|---:|---:|---|---|
| NHL / NHL reference control | 58.76% | 57.47% | shot_quality | 62.64% | +5.17pp [+1.94, +6.67] | 0.23493 | 0.66305 | 174 / 100.00% | constrained development; audit retained; no shadow |
| NBA / NBA displayed primary | 64.79% | 65.68% | NBA-B_pooled2024_2025 | 65.43% | -0.24pp [-1.17, +0.64] | 0.21547 | 0.61894 | 2462 / 100.00% | constrained development; audit retained; no shadow |
| NFL / NFL V4 | 67.38% | 74.44% | qb_counts | 68.89% | -5.56pp [-18.61, +4.44] | 0.21188 | 0.61428 | 90 / 100.00% | constrained development; audit retained; no shadow |
| CFB / CFB V1 | 68.65% | 67.76% | qb_counts | 69.74% | +1.97pp [-1.52, +5.58] | 0.20779 | 0.60669 | 152 / 100.00% | constrained development; audit retained; no shadow |
| CBB / CBB V1 / existing challenger retained | 71.44% | 67.54% | opponent_adjusted | 60.86% | -6.69pp [-10.16, -3.44] | 0.23222 | 0.65710 | 2243 / 100.00% | constrained development; audit retained; no shadow |

These are representative predeclared feature-family comparisons, not five winning selections. NHL shot quality was the sole advanced family with better validation Brier. CBB opponent adjustment was selected on January raw Brier before evaluation; four factors was not. NFL/CFB QB counts show the requested isolated hypothesis, including failures. NBA pools the same fixed profile hypothesis across both evaluation seasons; neither season is hidden. Original prospective percentages are context, not matched frozen forecasts. Same-cutoff frozen forecasts were not established for these historical cohorts. No independent holdout exists.

## What the new data showed

- NHL: independent unblocked-attempt shot-quality estimation was feasible. Its chronologically frozen prior-game aggregates improved winner accuracy on 174 development games, but the paired Brier interval includes no improvement. Geometry/manpower alone regressed. Team-level goalie history improved in evaluation but failed validation selection; actual target starters were never used. Platt calibration often harmed probability quality, so no calibrated upgrade is claimed.
- NBA: both evaluation seasons were tested. Prior-observed player profiles and rotation summaries did not deliver stable incremental probability value. Verified-roster/availability/replacement-impact experiments remain blocked.
- NFL: QB counts, QB EPA and OL continuity each worsened proper scores on 90 matched games. The combined family stopped under its declared rule. Preserve frozen V4.
- CFB: QB history increased accuracy but worsened probability quality, including against separately calibrated controls. A tiny opponent-adjustment signal remains uncertain. Bowls remain unsupported and identity quarantine is unchanged.
- CBB: preselected opponent adjustment disappointed. An unselected four-factor variant looks more interesting, but its paired calibrated gain remains inconclusive and cannot be relabeled a preselected winner. No-shrinkage was harmful.

## Capture and next gates

Manual isolated collectors acquired 78 current observations across all five sports, verified raw hashes and unchanged replay deduplication. Schedule/directory facts are not announced game availability. Live goalie, injury-transition, lineup, opt-out and verified venue-affiliation collectors remain unestablished; manual announcement intake is unverified and fixture-tested. Disabled schedules remain outside production workflows.

Historical source publication/vintage and operational source parity remain blockers. Grade-B historical evidence does not itself prevent future shadow testing, but it cannot substitute for the verified live inputs, stable probabilities and operational safeguards Gate B requires. There are no independent future results and no Gate C qualification.

See TEST_RESULTS and PRESERVATION_VERIFICATION for actual closing checks. Review SHADOW_TESTING_PROPOSAL and PHASE_2D_HANDOFF before separate authorization. No Phase 2D/Phase 3, scheduled activation, deployment or promotion occurred.
