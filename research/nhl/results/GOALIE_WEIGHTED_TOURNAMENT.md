# NHL Weighted Goalie Follow-up

Development results only; 2025–26 excluded. Fixed .905 / 300-shot prior; no prior tuning. Starter usage uses prior team starts; player shot-weighted history follows identity across teams/seasons and expires after 365 days. All outcomes update after the entire date is predicted.

| Candidate | Accuracy | Brier | Log loss | Seasons improving Brier | Eligible |
|---|---:|---:|---:|---:|---|
| advanced_all_w20 | 60.65% | 0.233891 | 0.659990 | 0 | False |
| advanced_weighted_mixture | 60.42% | 0.233951 | 0.660139 | 3 | False |
| advanced_weighted_probable | 60.58% | 0.233955 | 0.660133 | 2 | False |
| advanced_weighted_workload | 60.35% | 0.234144 | 0.660569 | 2 | False |

keep team-stat leader unless a goalie candidate improves aggregate Brier/log loss, does not reduce accuracy, and improves Brier in at least 3 of 4 seasons
