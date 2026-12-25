# Pregame revision strategy diagnostics

Preserved original audit comparisons remain95→94 NFL wins/141,234→234 CFB/328,231→230 NBA/355 and121→120 NHL/192. Those full-cohort descriptions are not tuning gains and are not overwritten. The experiments below reuse that frozen audit extraction with explicit identity/timing restrictions, and are retrospective, not newly observed prospective strategy outcomes.

## Locked finite strategies

Compare no-change, full saved refresh,50/50 probability blending, and using the final forecast only when its confidence distance from50% is at least2 or5 percentage points. Thresholds are predeclared, not optimized continuously. “Threshold” applies to the final probability regardless of whether a winner flip occurs. For each sport, earliest60% dates establish the historical development period; next20% select policy by log loss; latest20% are one final diagnostic. There is no final-block reselection. Match exact gameID, ordered home/away IDs, kickoff and outcome; require both saved timestamps before kickoff and final not earlier than original. Source capture timing from the audit is checked, but underlying new information's publication time is not independently reconstructed.

NFL uses first versus final saved ledger; CFB uses first versus final archived receipt. NBA availability and NHL goalie comparisons are **paired alternative models**, not successive refreshes of one model. They cannot be interpreted as causal injury/goalie value; model/source selection and coverage differ. Indiana/UCLA and disputed CBB cases remain quarantined. CBB lacks a comparable archived first-versus-final revision cohort here; do not manufacture one from its challenger comparison.

|Sport|Validation policy|Final diagnostic N|Initial → policy accuracy|Initial → policy Brier|Flips helpful/harmful|
|---|---|---:|---|---|---|
|NFL|no_change|29|58.62% → 58.62%|0.2125 → 0.2125|0/0|
|CFB|full_refresh|66|68.18% → 68.18%|0.1971 → 0.1927|1/1|
|NBA|blend_half|26|53.85% → 57.69%|0.2587 → 0.2607|1/0|
|NHL|flip_threshold_005|19|68.42% → 68.42%|0.3649 → 0.3606|0/0|

All20 sport/policy attempts, proper scores, ECE, flips and1000 UTC-date-block bootstrap intervals are in `evidence/calibration/run_20261216_v2/revision_results.json`. Exact matched IDs and split choices appear in each `<SPORT>_revision_protocol.json`. Eligible pair totals after restrictions: NFL138,CFB327,NBA244,NHL192. Coverage differences from the original audit are explicit, including three NFL rows whose normalized capture time does not satisfy the required ordered pregame comparison. Both observations of each game remain in one date partition. Do not interpret100% conditional matched coverage as schedule-wide coverage.

## Conclusions

No consistent winner-accuracy benefit is demonstrated. NFL selected no-change. CFB full refresh yields one helpful and one harmful final-block flip, unchanged accuracy and uncertain Brier improvement. NBA half blending wins one extra pick in26 games but worsens Brier/log loss; it is not a validated availability improvement. NHL's19-game later block has no winner flips under its validation choice and probability scores remain poor, despite a small paired Brier reduction. Confirmed-goalie provenance must be verified before any broader assertion.

All final diagnostics reuse previously audited outcomes; targets are not prospective promotions. Missing historical source transitions prevent identifying whether injury double counting, player impact, late publication or a noisy numerical adjustment caused individual flips. These require verified earlier feature/report transitions and no-change controls. Do not change production revision policy from these small diagnostics.

Phase1's new revision registry is the correct future source: preserve original, observed capture and kickoff lock, record update reasons/source hashes, and evaluate first/closing on the same eventually graded games. Existing reconstructed migrations remain reconstructed and cannot become prospective closings. At research start, NFL has16 observed games paired with reconstructed originals, and NBA/CBB observed histories exist; without suitable graded matched outcomes they cannot yet validate a new policy. CFB/NHL accepted revision histories remain blocked by scope/input review. Future assessment must retain every supported game, report blocked coverage, and freeze validation-selected policies before evaluating future finals.
