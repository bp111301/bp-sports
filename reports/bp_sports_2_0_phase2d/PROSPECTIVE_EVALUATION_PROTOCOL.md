# Independent prospective evaluation protocol — inactive

The machine-readable draft is `evidence/evaluation/protocol_v1.json`. It locks the Phase 2C v4 shot-quality bundle SHA, shot estimator, research control, feature code and preprocessing definitions. It does not retrain a model. Evaluation start is null; no qualification cohort or shadow job is active. The failed Phase 2C Platt calibration is excluded: the candidate uses raw probabilities only.

## Cohort and prediction policy

Eligible scope is official NHL regular-season games after a separately approved future start, with exact ordered game/team identities. Every scheduled game in scope remains in the coverage denominator, including blocked, missing and unmatched cases. Freeze the final activation specification before future outcomes; operational smoke predictions cannot be selected retrospectively into it.

The initial record is the first valid immutable original between 24 hours and 60 minutes before the earliest independently known start. The closing record is the last valid append-only pregame revision no later than start minus 60 minutes. Primary analysis uses closing; initial is reported separately. All source knowledge must precede actual creation and cutoff. Frozen feature calendar rules remain distinct from forecast creation time: target and previous UTC-day game statistics are excluded exactly as in Phase 2C. Schedule/opponent changes trigger revalidation; a game that has started never reopens for revisions.

The primary control is the locked Phase 2C rating model on the same game, ordered identities, inputs and cutoff, generated within five minutes of the candidate. An actual frozen production NHL forecast is an additional comparator only where comparable saved records exist. Missing controls remain missing; no reconstructed forecast is labeled prospective. A constant comparator must be fixed from training data before activation.

## Metrics and minimum sample

Primary endpoint: candidate minus control Brier score on the conditional matched cohort. Proposed success requires an estimated reduction of at least 0.002 and a 95% upper bound below zero. Secondary endpoints include log loss, winner accuracy, calibration, initial/closing changes, source failures and coverage. Accuracy noninferiority uses a predeclared −2 percentage-point margin. Examine temporal, missingness and confidence strata; no tiny confidence bucket establishes superiority.

Planning uses the exposed 174-game development cohort solely for variance estimates. Paired Brier-difference SD is 0.03040; winner discordance is 6.32%. With alpha 0.05, power 0.80 and an assumed 2x dependence sensitivity, a true 0.002 Brier improvement suggests **3,628 matched games**; an accuracy improvement of 2 points suggests 2,466. The proposed fixed minimum is the larger, **3,628**. These are approximate design calculations, not prospective evidence, an observed design effect, or a complete joint power guarantee for every safety endpoint. Small gains could require several seasons; no calendar deadline is promised.

An owner-approved nonselection operational pilot may estimate actual dependence and supported coverage. Any changed sample target requires a new locked protocol before the independent cohort opens; pilot outcomes cannot later be called untouched qualification. Use paired UTC-week blocks with season stratification, plus team/date dependence sensitivity; disclose few-cluster limitations. If additional candidates or primary endpoints are introduced, revise multiplicity control before collection rather than quietly reusing this single-primary-test alpha.

## Reporting, stopping and gates

Daily/weekly and rolling summaries are descriptive and clearly preliminary. No positive-efficacy interim stopping, repeated tuning or favorable-week selection. Conduct one fixed final analysis after the locked minimum and settlement of its included games. Integrity/leakage or post-start editing stops and quarantines the affected pipeline immediately; critical source failures block forecasts and remain visible. Operational stops are separate from efficacy decisions.

Proposed thresholds are at least 95% eligible prediction coverage and 99% successful eligible captures. Final promotion also requires acceptable probability/calibration behavior, comparable coverage, independent evidence, preservation verification, owner approval and safe rollback. Failure of final criteria means no promotion, not more tuning on the same opened cohort.

Gate B does not require prior prospective superiority. It requires credible locked artifacts, verified live parity, identities, cutoffs, safe missingness, feasible inference and this predeclared protocol. The actual Gate B decision is recorded in NHL_SHADOW_READINESS and CANDIDATE_QUALIFICATION. Gate C remains outside Phase 2D.

## Compatibility envelope version 2

The authoritative next-review draft is `evidence/evaluation/protocol_v2.json`. Version 1 remains preserved for the original strict validator, which blocks the current provider ID68. Version 2 pins the separately versioned compatibility adapter, source guard and authoritative current identity manifest while preserving all shot/game/control weights and feature arithmetic. No59→68alias or history transfer is made. The candidate identifier changes; no retrospective result is recomputed or relabeled independent.

Both drafts remain inactive, with null start and no owner approval. The current adapter is scoped to2026–27, while3,628 games exceed one NHL season. Before any activation, declare and review additional-season compatibility/cohort rules or separately scoped cohorts; no silent rollover or pooling across changed model specifications is authorized. Current Gate B gaps are retained explicitly in the version2configuration.
