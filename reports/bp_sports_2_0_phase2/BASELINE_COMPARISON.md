# Baseline comparison

## Original and updated prospective records

Original Dec14 audit snapshot is retained byte-referenced in evidence/original_audit_baselines.json. Updated metrics use six pinned branch snapshots, the snapshot clock, original first-saved forecast policy and confirmed saved outcomes. The legacy audit normalization is reused for comparability, including its explicit unknown-start/identity limitations; it is not a trustworthy-input waiver for training. Primary records may include previously saved disputed results, which are not rewritten or silently cleaned away. Updated evidence is under evidence/updated_baselines_v2. Version1 used an earlier fixed cutoff and is retained as superseded, not canonical.

| Sport | Original W–L / accuracy | Updated W–L / accuracy | Updated Brier | Updated log loss |
| --- | --- | --- | ---: | ---: |
| NFL | 95–46 / 67.38% | 96–46 / 67.61% | 0.2092 | 0.6047 |
| CFB | 346–158 / 68.65% | 346–158 / 68.65% | 0.2089 | 0.6067 |
| NBA | 230–125 / 64.79% | 238–130 / 64.67% | 0.2214 | 0.6344 |
| NHL | 285–200 / 58.76% | 291–210 / 58.08% | 0.2759 | 0.9549 |
| CBB | 1318–527 / 71.44% | 1356–534 / 71.75% | 0.1847 | 0.5451 |

These changes reflect additional graded games and cohort mix, not a model update or causal performance gain. NBA displayed primary mixes legacy/team/injury selections; NHL is experimental; CBB is a candidate record.

## New model comparisons

| Sport | Frozen / original prospective | Challenger | Matched baseline diagnostic | New untouched holdout | Reused diagnostic | Paired gain | Brier | Log loss | N | Coverage | Accuracy gain 95% CI | Qualification |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| NFL | NFL V4 first / 67.38% | full | 64.29% | unavailable; future unopened | 64.29% | +0.00pp | 0.2191 | 0.6298 | 14 | conditional matched cohort | [-100.00, +8.33]pp | not qualified |
| CFB | CFB V1 first / 68.65% | qb_recent_platt | 70.70% | unavailable; future unopened | 71.09% | +0.39pp | 0.1834 | 0.5426 | 1536 | conditional matched cohort | [-0.49, +1.27]pp | not qualified |
| NHL | NHL reference_control / 58.76% | platt_all_logistic | 53.58% | unavailable; future unopened | 54.42% | +0.84pp | 0.2504 | 0.6943 | 1312 | conditional matched cohort | [-1.43, +2.90]pp | not qualified |
| NBA | NBA displayed primary / 64.79% | logistic_elo | 57.14% | unavailable; future unopened | 61.22% | +4.08pp | 0.2472 | 0.6937 | 49 | conditional matched cohort | [-3.12, +16.13]pp | not qualified |
| CBB | CBB V1 candidate / 71.44% | hist_boost | 80.36% | unavailable; future unopened | 78.12% | -2.23pp | 0.1557 | 0.4757 | 224 | conditional matched cohort | [-6.06, +1.09]pp | not qualified |

All probability metrics in this table are on reused diagnostics. Nothing in the untouched-holdout column is filled from previously seen labels. NHL's matched comparator is a newly fit simple logistic, not its frozen production model; frozen same-cohort probabilities were unavailable. CFB archived control is frozen-equivalent historical OOF, not the current prospective cohort. NFL's full logistic is a failed representative attempt, not a qualifying winner. The comparison JSON records full unique IDs, exact baseline proper scores, coverage denominators and paths.

Always-home, 50/50 proper-score, rating/Elo and logistic baselines are retained in each sport's complete results. Exact50/50 ties may mechanically choose home; that deterministic selection accuracy is not coin-toss skill. Contemporary market odds unavailable; no later closing line substituted. Existing challengers compared on the same saved game cohorts where possible, with timestamp differences disclosed.

Coverage: NFL only45/142 current graded games have eligible receipt features (14 reserved diagnostic); CFB1536/1536 on supplied historical diagnostic, with no verified full publication-vintage denominator; NHL1312/1312 cached diagnostic, not all historical schedule/source coverage. NBA368/381 and CBB1890/1938 accepted source rows include pending exclusions; diagnostic coverage49/49 and224/224. None of these imply complete live supported-game coverage.
