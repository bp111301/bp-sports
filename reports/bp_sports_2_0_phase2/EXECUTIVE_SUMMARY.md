# B.P. Sports 2.0 — Phase 2 research findings

The finite first research pass is complete across all five sports. **No new model qualifies for production or shadow activation.** New challenger training, ablations, calibration, missingness studies and paired diagnostics were executed; unsupported families and unsuccessful attempts are documented. Production remains unchanged. The untouched-final/prospective qualification checkpoint is blocked by unavailable new independent outcomes and source-vintage gaps, not filled using previously seen labels.

## Comparison

| Sport | Frozen / original prospective | Challenger | Matched baseline diagnostic | New untouched holdout | Reused diagnostic | Paired gain | Brier | Log loss | N | Coverage | Accuracy gain 95% CI | Qualification |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| NFL | NFL V4 first / 67.38% | full | 64.29% | unavailable; future unopened | 64.29% | +0.00pp | 0.2191 | 0.6298 | 14 | conditional matched cohort | [-100.00, +8.33]pp | not qualified |
| CFB | CFB V1 first / 68.65% | qb_recent_platt | 70.70% | unavailable; future unopened | 71.09% | +0.39pp | 0.1834 | 0.5426 | 1536 | conditional matched cohort | [-0.49, +1.27]pp | not qualified |
| NHL | NHL reference_control / 58.76% | platt_all_logistic | 53.58% | unavailable; future unopened | 54.42% | +0.84pp | 0.2504 | 0.6943 | 1312 | conditional matched cohort | [-1.43, +2.90]pp | not qualified |
| NBA | NBA displayed primary / 64.79% | logistic_elo | 57.14% | unavailable; future unopened | 61.22% | +4.08pp | 0.2472 | 0.6937 | 49 | conditional matched cohort | [-3.12, +16.13]pp | not qualified |
| CBB | CBB V1 candidate / 71.44% | hist_boost | 80.36% | unavailable; future unopened | 78.12% | -2.23pp | 0.1557 | 0.4757 | 224 | conditional matched cohort | [-6.06, +1.09]pp | not qualified |

Full IDs, paired baseline Brier/logloss, exact coverage and artifact paths: evidence/consolidated_v1/model_comparison.csv/JSON. “New untouched holdout” unavailable is deliberate: cached historic seasons/current audit outcomes were already exposed. These diagnostic numbers are **not new prospective results**. NHL matched control is a new simplelogistic, not its frozen model; frozen same-cohort historical predictions unavailable. CFB historical OOFcontrol is a different cohort from68.65%originalprospective. NFLfull is a failed representative attempt, not a winning selection.

## Findings and direct decisions

1. **Which models improved?** CFBrecent-QB+Platt gives a small reused diagnostic gain:71.09%vs70.70%, Brier.1834vs.1844. Accuracy interval includes0 and source-vintage proof incomplete. NBAraw Elo accuracy rises on49games but proper scores worsen; CBBrefit regresses against80.36%frozen diagnostic; NFLrefits worsen proper scores; NHLvalidation improvement fails laterseason. No stable new upgrade demonstrated.
2. **Feature value:** no new feature family has established durable predictive value. CFBQB-history/calibration combination is a follow-up signal, not causal QB attribution; matched no-QB calibration would still need a new independent evaluation. NHLspecial-team validation signal does not survive laterseason; NBArest/efficiency additions did not beat its simple Elo model. More features are not automatically progress.
3. **Failed experiments:** sixfootball logistic/ablation fits, eightbasketball fits,10NHLvariants and25calibration/20revision-policy comparisons retained with finite configs and stopping evidence. NHLboost/RF, NFLdropQB/dropEPA, CBBrefit and CFBisotonic did not earn qualification. Implementation failures corrected in separate immutable versions; no unfavorable scientific result removed.
4. **NHL confidence:** newmodel validation estimates avoid the old near-certain extremes, and fitted fallback stays finite under synthetic loss. Laterdiagnostic stillBrier.25038/logloss.69430, failing even50/50proper-score goals. Calibrating old compromised estimates also remains poor. **Underlying NHL confidence is not repaired**; Phase1suppression stays. xG/GSAx/goalie/stale-publication evidence needed before stronger research.
5. **Revisions:** no consistent winner/probability benefit from tested no-change/full/blend/threshold policies. A small NBAblend winner gain worsens proper scores; CFBhelpful/harmful flips cancel; goalie confirmations do not establish superiority. Reconstructed events are never relabeled observed. Do not change live revision policy from these diagnostics.
6. **Existing challengers:** full strict CBBexisting paired1890games remains competitive:74.60%vs74.18%, Brier.16218vs.16924, accuracy-gainCIincludes0. Neutral311games regress59.49%vs60.45%; not uniform promotion evidence. NBAcurrent availability256games165wins eachside, slightly worse proper scores. NHLconfirmed goalies120/192vs121control wins, despite slightly better proper scores. Existing challengers should remain comparators, not automatically replace frozen models.
7. **Shadow qualification:** none. Inert planning proposal lists no eligible candidates, no workflow is created/activated. Future capture requires separately approved source contracts, locked candidate bundle and unopened evaluation period.
8. **Data needs:** verified historical publication clocks, ordered team/player identity, same-cutoff injury/lineup/goalie transitions, replacement minutes/impact, offensive-line/confirmedQB history, reliable xG/shot quality, and CFBpostseason opt-outs/rosters. Contemporaneous odds unavailable. No paid API was purchased.
9. **Unverified:** original source publication arrival/provider revision history, complete featureownership in quarantined cases, hosted newmodel runtime compatibility, owner403security settings, future notification/operational rates and an untouched final candidate holdout. See REMAINING_LIMITATIONS.
10. **Preservation/tests:**388main tests and46legacyresearch tests passed;169declared new artifact/source hash entries pass. Fresh six-branch325frozen artifact entries and25ledger paths preserve originals; every original tracked file in research tree unchanged. No schedules/production dependencies or app functionality altered.

## Next step per sport

- NHL: prioritize timestamped trustworthy source construction and a stronger stable team-rating baseline; stop tuning the exposed2025–26diagnostic.
- NBA: collect equivalent-cutoff availability with replacement-player/expected-minute provenance; expand temporally diverse development data.
- CBB: retain existing challenger as a comparator, investigate neutral-site weakness and small gain uncertainty before further new refits; conference/lower-coverage labels need independent evidence.
- NFL: preserveV4; grow verified receipt cohorts and test separate QB/line hypotheses on sufficient independent data rather than fitting28examples harder.
- CFB: verify ownership and separate QB-history value from calibration on a new cohort. Bowls stayunsupported absent reliable opt-out/roster evidence.

## Artifacts and review

Branch `research/bp-sports-2-phase2`; setupcommitb4bdce6ee, experiment-source/artifactcommitb794ff0c8, final reports/archive in subsequent review commit. Canonical run paths and reproduction contracts are in REPRODUCE.md; all18requested report types are here. Progress continuity: ../bp_sports_2_0_implementation/PHASE_2_PROGRESS.md. Shareable archive: B.P._Sports_2.0_Phase_2_Research_Review.zip, excluding rawlarge datasets, binaries, unrelated artifacts and secrets. No merge or Phase3began.

[Calibration curves](figures/calibration_diagnostics.png) illustrate diagnostic uncertainty; bucket intervals are binomial and do not account for repeated-team/date dependence. Prospective sample planning uses observed discordance plus explicit sensitivity assumptions; small historical accuracy gains can need thousands of future games. Read PROSPECTIVE_VALIDATION_PLAN before approving further capture.
