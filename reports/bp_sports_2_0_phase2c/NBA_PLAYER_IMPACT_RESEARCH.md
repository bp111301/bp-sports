# NBA player profiles and rotation research

The newly acquired player archive did **not** establish useful incremental prediction value in this finite first pass. Prior player-profile inputs slightly improved 2025 winner accuracy but worsened Brier and log loss; the earlier evaluation fold was also unfavorable. Adding observed rotation summaries materially harmed 2024 development performance. These families are stopped without further tuning. The team-only control remains the comparison model. No NBA candidate is recommended for shadow activation.

## Data, evidence and cutoffs

Actual inputs are the three SHA-verified Phase 2B SportsDataverse player archives: 96,689 player-game rows, 3,692 provider season-type-2 games, 30 exact ESPN teams, labels 2023–2025. The 2024 and 2025 labels each contain 1,231 games; provider cup/standings scope ambiguity remains explicit. No game was removed based on prediction difficulty or outcome. The three source hashes and the new 3,692-game feature-table hash are in `evidence/nba/dataset_manifest_v3.json`; bulk tables remain at `/workspace/bp-phase2c-data/nba/profiles_v3`. No download was repeated.

All features are fixed at target UTC-date start. An entire intervening UTC day is embargoed: only events on dates strictly before cutoff date minus one day can update ratings, player profiles or population averages. This guarantees more than 24 hours of event-to-cutoff lag. It assumes earlier completed box scores were available by that reconstruction cutoff; original publication, correction vintage and completion timestamps are not established. Results are constrained chronological development (L2), with exploratory prior-observed association proxies, never independent point-in-time qualification (L3). No untouched independent result exists.

## Predeclared finite models

`protocol_v3.json` was written before fitting. There are exactly three fixed regularized logistic models per evaluation fold (C=0.1), with train-only median imputation, missing indicators and standard scaling. No parameter search, post-result feature selection or additional algorithm trial occurred. One fixed Platt calibrator (C=1) is fitted on a separate later calibration block for every model.

- **NBA-A:** pregame Elo difference (fixed K=20, home offset 65 in rating updates, 75% season carryover), shrunk last-ten score/margin histories, rest and season-history differences. Opponent strength enters through relative Elo. This is a research control, not a reproduced frozen NBA forecast.
- **NBA-B:** adds player prior-five-game points/rebounds/assists/turnovers per 36 and scoring-efficiency profiles, aggregated using prior observed minutes. Limited player samples shrink toward population rates built from only already embargo-eligible observations, with five pseudo-observations. These box-score summaries do not measure causal player impact.
- **NBA-D proxy:** adds prior observed rotation overlap, top-three minute concentration, roster-proxy size, observation age and explicit minute missingness. It tests historical role summaries, not a verified absence/replacement-impact adjustment.

Player membership comes exclusively from earlier observed team associations within 14 UTC days, season reset, removing athletes last observed on another team. **Actual target-game participants, starter flags, active flags and target minutes never define the pregame roster or predictors.** The association set can retain departed/inactive players and miss acquisitions. Missing source minutes stay unknown; weighted summaries omit unobserved minute weights and expose their missing fraction rather than treating those athletes as healthy or available.

Verified known-roster NBA-C is blocked. Availability-adjusted NBA-E is blocked by missing historical publication transitions and injury-name-to-canonical-ID mappings. The inherited conserved replacement-minute mechanism remains a mechanical scenario framework; no calibrated injury probabilities, causal impact weights or actual absence estimates were invented. No true historical availability-adjusted replacement model was fitted.

The first fold trains on the first 70% of distinct 2023 UTC game dates, calibrates on the remaining 2023 dates, and evaluates all 2024 games. The second trains on all 2023 plus the first 70% of 2024 dates, calibrates on the remaining 2024 dates, and evaluates all 2025 games. Earlier observed outcomes can update later historical features, while model/calibration weights remain fixed during each evaluation season. Both folds were declared in advance; neither is advertised as unopened.

## Matched results

| Evaluation label | Model | Games | Raw accuracy | Raw Brier | Raw log loss | Paired raw accuracy delta, 95% CI | Calibrated accuracy | Calibrated Brier | Calibrated log loss |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| 2024 | NBA-A | 1,231 | 64.91% | 0.21742 | 0.62353 | +0.00 pp [+0.00, +0.00] | 65.64% | 0.21444 | 0.61727 |
| 2024 | NBA-B | 1,231 | 64.34% | 0.21810 | 0.62445 | -0.57 pp [-1.95, +0.97] | 65.64% | 0.21603 | 0.62081 |
| 2024 | NBA-D | 1,231 | 62.88% | 0.22025 | 0.62979 | -2.03 pp [-3.63, -0.41] | 65.31% | 0.21881 | 0.62723 |
| 2025 | NBA-A | 1,231 | 66.45% | 0.21241 | 0.61230 | +0.00 pp [+0.00, +0.00] | 66.13% | 0.21338 | 0.61476 |
| 2025 | NBA-B | 1,231 | 66.53% | 0.21284 | 0.61342 | +0.08 pp [-0.84, +1.06] | 66.53% | 0.21391 | 0.61605 |
| 2025 | NBA-D | 1,231 | 66.45% | 0.21281 | 0.61347 | +0.00 pp [-1.31, +1.23] | 66.94% | 0.21371 | 0.61564 |

All comparisons cover identical games and have 100% model-output coverage, including cold starts. Coverage does not establish availability of historical pregame inputs. Paired intervals use 500 fixed-seed UTC-calendar-week cluster bootstrap draws; this retains some dependence within weeks but does not eliminate repeated-team dependence across weeks or multiplicity. Exact paired Brier/log-loss intervals, sample wins/losses, chronological monthly blocks, confidence-bucket sample counts, diagnostic slopes/intercepts and inference/training costs are in `results_v3.json`.

NBA-B 2025 accuracy delta is +0.081 percentage points, with 95% interval −0.843 to +1.063 points; Brier delta is +0.000432, interval −0.000907 to +0.001673 (positive is worse). NBA-D 2024 accuracy delta is −2.031 points, interval −3.629 to −0.406; Brier deterioration is positive even at the lower bootstrap bound. The favorable 2025 calibrated accuracy of NBA-D does not offset weaker probability quality or earlier-fold harm. Calibrator choice is not changed after these results: Platt helped the 2024 control but harmed its 2025 Brier/log loss, so stability is not established.

The original prospective audit's 64.79% is a different cohort and evidence level. These historical percentages do not establish an improvement over that deployed record or over a frozen model whose matching cutoffs/forecasts were not joined here.

## Robustness, freezing and reproducibility

All-null player/rotation sources (including stale-profile policy) preserve finite predictions on every evaluated game through train-fitted missingness handling. Raw mean absolute probability changes are about 6.5–7.6 percentage points, which is meaningful sensitivity, not proof of a trustworthy fallback. Raw Brier with all player inputs absent ranges from 0.21780/0.21734 in 2024 to 0.21488/0.21600 in 2025 for NBA-B/D. Invalid canonical team identity is rejected before frozen inference. No arbitrary confidence cap was introduced.

Six immutable JSON model specifications retain coefficients, scaling/imputation statistics, missing-indicator order and independent calibrator parameters. `nba_replay.py` replays them without refitting. All 7,386 raw/calibrated game-model predictions matched independently replayed weights within 1e-12. `predictions_v3.csv` preserves both raw and calibrated probabilities. Source/protocol/table hashes were independently rechecked. Reliability data and an SVG curve are retained; confidence-bin intervals are descriptive and do not remove temporal dependence.

Ten deterministic tests passed, covering intervening-day embargo, target outcome/participant exclusion, prior transfers, stale/unknown profiles, same-day rejection, train-only preprocessing, immutable outputs, paired identical-model deltas, locked JSON replay and invalid team rejection. An early numerical test exposed overflow from reconstructing logits as log(p/(1-p)); using the model's exact linear decision function corrected it without capping probabilities. Two preprocessing attempts were stopped before any fit to enforce the full embargo and improve prior-population shrinkage; their source/protocol snapshots remain retained. No fitted unfavorable experiment was discarded.

The full acquisition-free run took approximately 64.17 seconds on the selected Linux CPU runtime with numeric threads limited to one. Exact fitting and inference timings are in the result registry. Reproduce new fits only into a fresh versioned output path, using the verified source hashes and predeclared protocol. For existing results, replay locked weights over the saved feature table and compare `predictions_v3.csv`; this does not require downloading data or refitting.

## Qualification and next steps

Gate A supports retaining the transparent control, reproducible hypotheses and negative results as research evidence. There is no credible development lead justifying continued broad tuning of these profile/role-summary families. Gate B is not passed: historical association proxies are not reliable live rosters, archived availability timing/crosswalks are missing, source rights/vintage need review, and probability-quality improvements are absent. Gate C is unavailable without independent prospective evidence and owner approval. No collector or shadow schedule was activated.

The useful next step is independently timestamped roster and injury-transition capture, followed by a new predeclared residual availability/replacement hypothesis with verified identities and a fresh evaluation protocol. Do not infer absences from missing box records, count the same absence twice through team ratings and adjustments, or tune these exposed seasons until they appear favorable. Frozen models, historical records and all Phase 2A/2B artifacts remain unchanged.
