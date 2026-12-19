# Cross-sport confidence calibration research

## Evidence and protocol

This is **retrospective calibration research on the preserved December14 audit cohort**, not updated live results and not newly prospective predictions. The original forecasts were saved prospectively; fitting/calibration diagnostics now reuse their outcomes. The audit had already exposed aggregate results. Therefore even the held-back final chronological block is called **final diagnostic**, never an untouched independent promotion holdout.

Runner: `research/phase2_20261216/calibration/run.py`. Finite methods predeclared before fitting: raw control, regularized logistic Platt scaling, isotonic regression, regularized two-input beta calibration, and temperature scaling. Chronological split by distinct UTC game dates:60% calibration-fit,20% validation selection by log loss,20% final diagnostic. No split mixes dates or a game's revisions. Frozen model weights are never loaded or modified. All25 attempts, including regressions, remain recorded. No calibrator was refitted on validation/final data; there is no second tuning round after observing these diagnostics.

Exact game/date partition IDs, source SHA256 and choices before fitting are in `evidence/calibration/run_20261216_v2/registered_protocol.json`; each selection was persisted before its final evaluation. This cohort excludes quarantined CFB401869534 and CBB401920567/401929280 where present, invalid/unscored records and saved timestamps at/after kickoff. Counts/coverage denominator are in `coverage_detail.json`; conditional calibration coverage is100% of accepted final rows, not100% of the sports schedule. No contemporaneous archived market baseline exists here. Underlying source feature provenance is inherited from the audit, not repaired by calibration.

## Results

|Sport|Validation choice|Diagnostic N|Raw accuracy|Selected accuracy|Raw Brier → selected|Raw log loss → selected|Brier delta95% date-block CI|
|---|---|---:|---:|---:|---|---|---|
|NFL|raw|29|58.62%|58.62%|0.2125 → 0.2125|0.6078 → 0.6078|[0.0000,0.0000]|
|CFB|temperature|138|71.74%|71.74%|0.1966 → 0.1956|0.5815 → 0.5752|[-0.0130,0.0077]|
|NBA|raw|58|56.90%|56.90%|0.2440 → 0.2440|0.6863 → 0.6863|[0.0000,0.0000]|
|NHL|beta|100|58.00%|58.00%|0.3628 → 0.3506|1.5720 → 1.1937|[-0.0168,-0.0083]|
|CBB|beta|306|78.10%|72.88%|0.1599 → 0.1627|0.4833 → 0.4867|[-0.0038,0.0144]|

Brier confidence intervals use1000 paired resamples of entire UTC game dates, seed20261216, selected-minus-raw (negative better). Resampling does not fully resolve recurring-team or season dependence. The final blocks contain only8–14 dates, so uncertainty is substantial. Confidence ECE, descriptive slope/intercept, all method scores and50–59/60–69/70–79/80–89/90–100 buckets are machine-readable beside the protocol. Bucket Wilson intervals are binomial descriptive intervals and do not account for team/date clustering. Small/high-confidence buckets cannot establish a stable probability claim.

## Interpretation and failures

- NFL and NBA validation retained raw forecasts; added calibration was not reliably justified.
- CFB temperature scaling improved probability scores slightly without changing picks; the paired Brier interval crosses zero. It needs fresh prospective validation.
- NHL beta calibration reduced the severe log-loss problem but its later-block Brier/log loss remain worse than0.25/0.6931. The frozen source's missing-feature/extreme-confidence compromise persists. This is **not a repaired or trustworthy NHL model**, and calibrating invalid source inputs cannot qualify it. New robust team models must be considered separately.
- CBB beta won earlier validation but lost about5.23 percentage points of accuracy on the later block and worsened proper scores. Retain raw control; this failed attempt remains recorded rather than switching post hoc to another final-block winner.
- Platt/beta may move a winner boundary; temperature is sign-preserving. This is actual model calibration research, never a presentation-only confidence cap.

First run `run_20261216_v1` failed before fitting because cached timestamps use mixed ISO formats. Its failure is retained. Explicit mixed timestamp parsing enabled unique run_v2; no published output was overwritten. Seven focused calibration tests passed, including extreme0/1 probability handling, date partition disjointness and output overwrite refusal.

## Artifacts and decision

Research-only serialized calibrators, source cohort, predictions,25 comparison records, buckets, coverage, selection logs and SHA256 manifest are under `evidence/calibration/run_20261216_v2/`. They are independent research artifacts; model IDs are `phase2-cal-<sport>-<method>-20261216-v1`. The run directory v2 denotes the parser retry, not a second tuning round. CPU-only small1D/2D fits require milliseconds; no GPU, paid service or production dependency was added.

**No calibrator qualifies for activation or promotion.** Reasons include prior-label exposure, only one recent-season cohort, short date blocks, mixed NBA displayed model ownership, unreliable NHL source inputs, and no prospective evidence. Separate future shadow captures and an untouched future evaluation period are required. Production safeguards and raw forecasts remain unchanged.
