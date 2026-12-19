# NFL Phase 2 research

Status: completed finite exploratory experiments; no production or shadow activation. **No candidate qualifies for promotion.** All final metrics below are retrospective reused diagnostics, not genuinely prospective new-candidate forecasts or untouched holdout claims.

## Dataset and boundaries

{"raw_receipts": 1093, "invalid_or_ungraded_receipts": 80, "eligible_games": 45, "final_diagnostic": 14}

{"train": 28, "validation": 3, "reused_final_diagnostic": 14, "date_cutoffs": ["2026-12-07", "2026-12-13"]}

## Identical-cohort reused diagnostic

| Candidate | N | Accuracy | Brier | Log loss | Paired accuracy delta95% interval |
|---|---:|---:|---:|---:|---|
| frozen | 14 | 0.6429 | 0.1753 | 0.5282 | [0.0, 0.0] |
| v3 | 14 | 0.6429 | 0.1775 | 0.5342 | [0.0, 0.0] |
| elo | 14 | 0.7857 | 0.1920 | 0.5696 | [0.0, 0.16666666666666666] |
| always_home | 14 | 0.5714 | 0.4286 | 11.8419 | [-1.0, 0.0] |
| full | 14 | 0.6429 | 0.2191 | 0.6298 | [-1.0, 0.08333333333333333] |
| drop_qb | 14 | 0.6429 | 0.2206 | 0.6332 | [-1.0, 0.08333333333333333] |
| drop_epa | 14 | 0.6429 | 0.2248 | 0.6418 | [-1.0, 0.08333333333333333] |

The `coin` row uses deterministic home selection at the exact0.5 tie; its proper scores are the legitimate50/50 probability baseline. Expected random coin accuracy is50%, not that deterministic tie-rule accuracy. Always-home Brier/log-loss use a near-deterministic probability, so these proper scores are not a fitted home-base-rate baseline.

Uncertainty uses1000 paired bootstrap resamples of kickoff-date/season-week groups; it does not resolve team dependence, prior model selection or exposed labels. No odds baseline is fabricated.

## Findings and data limits

Only45eligible settled games have usable observed receipt features, yielding28train,3validation,14reused final diagnostic games. New regularized logistic full/drop-QB/drop-EPA variants all64.29% but materially worse proper scores than saved frozenV4. Elo achieves78.57% on14games but worse Brier/log loss; that tiny subset is not superiority evidence. FrozenV4 should remain unchanged. Original audit67.38% is the143-saved/141-graded first-forecast cohort, not this receipt subset.

Features and component probabilities are captured before kickoff; raw duplicate receipts collapse to the earliest eligible capture. Later final outcomes are labels only. Earlier first-saved forecasts without receipt features remain a coverage gap, not retrospectively reconstructed feature rows. Full-day partitioning avoids splitting games sharing a kickoff day. All source/current audit aggregates are exposed; no untouched holdout exists here.

## Ablations and blocked adjustments

Strongly regularized C=.01 logistic tested full current features versus dropping allQB-related fields and dropping EPA fields. QB removal slightly worsens probability scores; sample too small for reliable feature-value attribution. Offensive-line availability, timestamped weather and verified historical starter confirmations are not available at sufficient coverage, so separate line/QB-confirmation adjustments are blocked rather than guessed. Frozen spec already rejected pressure/sack proxies as core coefficients; no repeated expensive search was run.

## Reproduction and artifacts

Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /tmp/bp-audit-venv/bin/python research/phase2_20261216/football/run.py` with a **new unique OUT version**, since existing run paths fail closed. V1 retained the first exploratory output; V2 clarifies the0.5 tie baseline and persists separate calibration objects. No model family was retuned against final labels between versions. Source hashes, split-ID hashes, candidate selections, all attempted fit configurations, weights/calibrators, held-out prediction rows and artifact SHA256 manifest are in `research/phase2_20261216/football/runs/football-v3-20261216/`.

Recommended next step: review these exploratory failures/limits; obtain new point-in-time data and separately approve future prospective capture for any newly qualified candidate. No production merge, future holdout opening or Phase3 started.

## Correctness reexecution V3

V3 reran the identical finite experiment configurations after review, without tuning. NFL now strictly validates canonical game-ID away/home against ledger and QB evidence team tags, timezone-aware capture/cutoff/start clocks, earliest receipt/saved/official scheduled kickoff, finite complete feature snapshots, explicit QB review flags and archived probability bounds. Unconfirmed QB assumptions remain assumptions, never verified starters. All45eligible games remain;80ungraded receipts excluded; no cohort or metric changes. Three NFL research weight bundles are now serialized and SHA256-indexed. Existing V1/V2 outputs remain immutable. Thirteen targeted tests pass, including nine adversarial identity/time/missingness/review cases. The earliest known official scheduled kickoff is a conservative cutoff, not evidence of a separately archived actual first-play time.
