# NFL quarterback and offensive-line research

No new NFL feature family improved the matched development control's probability quality. Frozen NFL V4 is unchanged. No direct V4 comparison was possible: this study did not establish same-game, same-cutoff archived V4 predictions for the 2024 cohort. The original 67.38% prospective accuracy is a different cohort and is not the denominator for any improvement below.

## Declared design and actual data

The finite protocol was written before fitting (`research/phase2c_20261217/football/protocol_v1.json`). Version 2 corrects a CFB canceled-game history defect using the same models, hypotheses and splits; NFL predictions are unchanged. All earlier outputs remain retained. There was no hyperparameter search or retuning after evaluation.

The 272 regular-season games are split into 124 training games (September 5–October 31, 2024), 58 calibration games (November 3–28) and 90 development evaluation games (November 29–January 5, 2025). These are reconstructed historical development results, not an untouched or prospective qualification period. Inputs are inherited Phase 2B files whose SHA-256 references were checked before work. Ratings warm from cached 2023 regular-season results, regress 25% toward population mean at the season change, and update only after the UTC game day. Rolling margin history resets each season.

The fixed control uses Elo difference (K=20, home advantage 50 rating points), home/neutral flag, shrunk prior-five-game margin, observed rest difference and history-count difference. The model is regularized logistic regression (C=0.25), with training-only median imputation, missing indicators and scaling. No actual target starter or participant identity enters a prediction. Calendar game labels are not claimed to be exact kickoff or publication clocks. Prior source feature histories are at least 96 calendar-derived hours old; evaluation rating histories are at least four calendar days old. This satisfies the declared reconstruction lag, not proof of historical publication.

## Paired development results

All four experiments predict the same 90 evaluated games: coverage is 100% of completed non-tied evaluation targets. Accuracy ties at probability 0.5 select home, consistently across models.

| Experiment | Correct / 90 | Accuracy | Paired accuracy change | Brier | Log loss |
|---|---:|---:|---:|---:|---:|
| Research control | 67 | 74.44% | — | 0.20045 | 0.59116 |
| Prior QB count/completion/sack profiles | 62 | 68.89% | −5.56 points | 0.21188 | 0.61428 |
| Prior QB passing/rushing EPA | 63 | 70.00% | −4.44 points | 0.20797 | 0.60699 |
| Prior OL participant retention | 63 | 70.00% | −4.44 points | 0.20274 | 0.59448 |

Paired UTC-week cluster bootstrap accuracy intervals are −18.61 to +4.44 points for QB profiles, −9.88 to 0.00 for EPA and −9.20 to 0.00 for OL retention. There are only six evaluation week clusters, repeated teams remain dependent, and these intervals are descriptive development uncertainty. Full paired Brier/log-loss intervals, confidence buckets, reliability tables, regularized calibration diagnostics, month blocks, missingness and compute timings are retained in `evidence/football/run_v2/results.json`.

QB EPA improved calibration-block Brier but did not generalize to the evaluation block. OL retention failed the preregistered individual calibration-block improvement condition, so the combined challenger was not fitted. This stopping decision used calibration data, not evaluation outcomes. No features were added merely to obtain a favorable combined result.

A separate Platt fit on the 58 calibration games improved the control's Brier to 0.19010 and log loss to 0.57093; its accuracy became 72.22%. Calibrated QB profiles, QB EPA and OL retention have Brier 0.21113, 0.20771 and 0.20097 respectively. Calibration does not establish new information or superiority to frozen V4.

## Availability and robustness

The 6,215 archived injury rows are not joined by player names to incompatible PFR snap identifiers. Publication/transition evidence is absent; 54.48% missing report status remains unknown. QB availability, backups identified before cutoff, actual starting-line composition, future OL injuries and causal pass-protection impact therefore remain blocked. The OL feature describes overlap between past observed participant sets, not known future starters. EPA's historical model vintage remains unverified and the EPA ablation is Level 1 exploratory; count/participation models are Level 2 constrained development.

All-family missing features fall back to the matched raw control. A separate research-only guard and bounded real-row simulations verify all-missing fallback, stale-history (>35 days or unknown age) fallback and invalid-identity blocking. These are scenario tests; the development cohort did not exhibit stale-family outages. Partial missingness uses frozen training imputation. The guards have not been integrated into production or established live source parity. Raw and separately calibrated probabilities reproduce from immutable JSON model bundles to 1e-12 tolerance.

## Decision and reproducibility

The baseline and unsuccessful ablations are retained as Gate A research artifacts. No incremental NFL family is recommended for shadow testing. Gate B is blocked by lack of live feature parity and source-time evidence; Gate C is not assessed and no activation occurred. Further work should obtain additional independently dated seasons and verified QB/OL availability identities before expanding complexity.

Run with one numeric thread using `/tmp/bp-audit-venv/bin/python -m research.phase2c_20261217.football.research` in a new version directory; existing runs deliberately refuse overwrite. Do not blindly rerun completed `run_v2`. Replay/audit code is `football/audit.py`; compact predictions/models/results are in `evidence/football/run_v2`, derived feature tables and their explicit hashes are outside Git under `/workspace/bp-phase2c-data/football/run_v2`. No production files or earlier artifacts were changed.
