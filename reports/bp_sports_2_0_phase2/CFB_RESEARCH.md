# CFB Phase 2 research

Status: completed finite exploratory experiments; no production or shadow activation. **No candidate qualifies for promotion.** All final metrics below are retrospective reused diagnostics, not genuinely prospective new-candidate forecasts or untouched holdout claims.

## Dataset and boundaries

{"eligible": 4999, "evaluated": 1536, "ratio": 1.0, "quarantine_game": "401869534 excluded; absent historical cohort"}

{"train": {"n": 1977, "ids_sha256": "379b7622427394a6c31ea9ecd5b55b2b279f38cb32cc0d6f4139b6f071c3a4c4"}, "calibration": {"n": 735, "ids_sha256": "44477ce613c4917cb3cf7d5c4a5162f6fdcd078692189cec6693da47de7beb37"}, "validation": {"n": 751, "ids_sha256": "bf259767cc693009e563876ca04635d0a35be52837b5541a14d2e8ac2c9ebfe2"}, "reused_final_diagnostic": {"n": 1536, "ids_sha256": "c4c7828429cfd58960de4dfc9e858edf71cdc0e91300ec16c887c0812e0c9e03"}}

## Identical-cohort reused diagnostic

| Candidate | N | Accuracy | Brier | Log loss | Paired accuracy delta95% interval |
|---|---:|---:|---:|---:|---|
| archived_control | 1536 | 0.7070 | 0.1844 | 0.5437 | [0.0, 0.0] |
| always_home | 1536 | 0.5872 | 0.4128 | 11.4050 | [-0.14980263157894735, -0.09288318570505733] |
| coin | 1536 | 0.5872 | 0.2500 | 0.6931 | [-0.14980263157894735, -0.09288318570505733] |
| qb_all | 1536 | 0.7174 | 0.1863 | 0.5510 | [-0.0020695791322761507, 0.022425667913780895] |
| qb_recent | 1536 | 0.7155 | 0.1860 | 0.5502 | [-0.0030378057357366463, 0.01938141494219958] |
| no_qb | 1536 | 0.7155 | 0.1873 | 0.5535 | [-0.001800297274689919, 0.018660027108715293] |
| qb_recent_platt | 1536 | 0.7109 | 0.1834 | 0.5426 | [-0.00492104914534976, 0.012652123220818842] |
| qb_recent_isotonic | 1536 | 0.7057 | 0.1851 | 0.5942 | [-0.019893694722961146, 0.016250651041666668] |

The `coin` row uses deterministic home selection at the exact0.5 tie; its proper scores are the legitimate50/50 probability baseline. Expected random coin accuracy is50%, not that deterministic tie-rule accuracy. Always-home Brier/log-loss use a near-deterministic probability, so these proper scores are not a fitted home-base-rate baseline.

Uncertainty uses1000 paired bootstrap resamples of kickoff-date/season-week groups; it does not resolve team dependence, prior model selection or exposed labels. No odds baseline is fabricated.

## Findings and data limits

Archived control70.70%; recent-QB plus separately2022-fitted Platt71.09%, Brier0.1834 vs0.1844, log loss0.5426 vs0.5437 on1536 previously exposed2024–2025 games. The tiny accuracy improvement has an interval containing zero. Full-QB and recent-QB raw fits worsened probability quality; isotonic worsened final log loss. New selections used2023validation only. Current original prospective audit68.65% is a different cohort and cannot be compared directly to these backtest percentages.

Cached QB matrix is built from earlier-date passing counts, with recorded strict source-date checks; historical identities are verified against source schedules. It is a previous-QB-history proxy, not evidence of the upcoming confirmed starter. Complete historical source publication timestamps are unavailable, so timing proof establishes event chronology rather than exact publication arrival.

## Ablations and postseason

New finite families: archived-control logit + allQB counts, recent3QB-only, and noQB. Training median imputation/scaling fitted2019–2021 only. A separate2022calibration block fits Platt/isotonic;2023selects;2024/25is reused final diagnostic. No2026label or disputed401869534input enters fitting. Bowl opt-outs/transfer departures/roster availability lack contemporaneous archive receipts: separate bowl model blocked and frozenV1scope unchanged. No bowl model was created merely to fill cards.

## Reproduction and artifacts

Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /tmp/bp-audit-venv/bin/python research/phase2_20261216/football/run.py` with a **new unique OUT version**, since existing run paths fail closed. V1 retained the first exploratory output; V2 clarifies the0.5 tie baseline and persists separate calibration objects. No model family was retuned against final labels between versions. Source hashes, split-ID hashes, candidate selections, all attempted fit configurations, weights/calibrators, held-out prediction rows and artifact SHA256 manifest are in `research/phase2_20261216/football/runs/football-v3-20261216/`.

Recommended next step: review these exploratory failures/limits; obtain new point-in-time data and separately approve future prospective capture for any newly qualified candidate. No production merge, future holdout opening or Phase3 started.

## Missing-QB stress and inference cost

All QB inputs missing uses the training-only median imputer, while preserving archived control probability. Supplementary actual inference stress: {"candidate": "cfb_qb_recent_raw", "n": 1536, "inference_seconds": 0.0013609179950435646, "milliseconds_per1000": 0.8860143196898207, "missing_all_qb_mean_absolute_probability_change": 0.025200105103645135, "missing_all_qb_max_absolute_probability_change": 0.12194268524235913, "missing_all_qb_finite": true, "missing_all_qb_probability_range": [0.10171231692803942, 0.9747524943622512], "qualification": "descriptive stress only, no separately qualified missingness fallback; no activation"}. This descriptive stress does not establish a qualified production fallback.

## Correctness reexecution V3

V3 reran the identical finite experiment configurations after review, without tuning. NFL now strictly validates canonical game-ID away/home against ledger and QB evidence team tags, timezone-aware capture/cutoff/start clocks, earliest receipt/saved/official scheduled kickoff, finite complete feature snapshots, explicit QB review flags and archived probability bounds. Unconfirmed QB assumptions remain assumptions, never verified starters. All45eligible games remain;80ungraded receipts excluded; no cohort or metric changes. Three NFL research weight bundles are now serialized and SHA256-indexed. Existing V1/V2 outputs remain immutable. Thirteen targeted tests pass, including nine adversarial identity/time/missingness/review cases. The earliest known official scheduled kickoff is a conservative cutoff, not evidence of a separately archived actual first-play time.
