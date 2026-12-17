# CFB Phase 2B data acquisition

**Advancedpassing canonicalversion is now cfb_advanced_v2. Initialv 1 incorrectlyexcluded 13 legitimate sack-only appearances; corrected below. Originalv 1 Parquet is preserved unchanged. All 2951 rawrows are accepted after correct countvalidation; previous 2938/13 figures describe supersededv 1 only.**

Actual local acquisition and feature engineering completed. No model training, production change, workflow activation, frozen-artifact edit or Phase 2A overwrite.

Validated feature table: 764 games, 1528 team-game rows, 134 teams, season 2024. Stored outside Git at `/workspace/bp-phase2b-data/football/features_v4/cfb_pregame.parquet`; SHA-256`9a6276647ed68d6a3321489a764d84d8816dd6749be4b91b8fd3e7935b38b4e7`. This is reconstructed research, not verified historical publication availability. Exact inputs/access/hashes are in source_access.json and dataset/quality manifests beside this report's evidence.

Acquired 7642024 CFB matchups with exact numeric ordered teams, classification, neutral/venue IDs, and a new authoritative ESPN 401869534 snapshot. Constructed prior observed-game gap/scoring with a full-day embargo. Original cached QB-count matrix remains available from Phase 2A unchanged; no claim that the 764 already-archived games are newly discovered history. The information gain here is independently checked source access/identity and a reusable guarded schedule pipeline.

The archive also contains aggregate EPA, returning production, QB starter and weather fields. Without historical vintage evidence these may contain final-season/realized information and are NOT accepted as pregame inputs. CFBDAPIreturned 401, so authenticated richer data was not acquired or bypassed. A source schema containing an EPA field does not make that field Phase 2C-ready.

Official 401869534 currently lists Indiana ID 84 home and UCLAID 26 away. This independently confirms schedule orientation only. It does not establish ownership of the historical saved feature vector, so the existing quarantine remains unresolved and untouched. Neutral status/venue retained rather than inferred from display order. New/unknown aliases/conferences/classification require time-scoped provider IDs, not fuzzy-name corrections. Historical opt-outs, transfer departures and announced QB/roster availability remain insufficient: separate postseason model blocked; frozen V 1 bowls remain unsupported.

Missingness for exact feature columns: `{"game_id": 0.0, "team_id": 0.0, "date": 0.0, "season": 0.0, "game_type": 0.0, "model_scope": 0.0, "month": 0.0, "side": 0.0, "neutral_site": 0.0, "venue_id": 0.0, "classification": 0.0, "observed_gap_days": 0.08769633507853403, "rest_days": 1.0, "history_completeness": 0.0, "prior_games": 0.0, "prior3_scoring_mean": 0.08769633507853403, "source_history_max_date": 0.08769633507853403, "eligibility": 0.0}`. Initial-season histories deliberately null. Duplicate team-game rows 0; all nonmissing source history calendar dates precede target calendar dates. Publication completeness 0%: event date, first-observed/acquisition, provider Last-Modified and publication are distinct. One retrieval cannot estimate revision frequency.

Source/coverage strata by season/month/venue and validation receipts are in evidence/football/quality_coverage.json. Full raw and derived Parquet stay outside Git; only compact manifests and adapters committed. Reproduce from repository root using acquire.py (cached receipt reuse, bounded atomic download/restart), then build.py with a NEW feature output version. Identical raw hashes must be retained; future changed provider payloads require new receipt/version rather than overwriting. No broad Phase 2Crefit was performed.

## Correctness reexecution v 4

Raw bytes and features_v1/v 2/v 3 remain unchanged locally. Canonical features_v4 adds explicit semantics: CFB observed gaps are not complete-schedule rest; rest_days staysnull unless independently validated completeness is provided. Validated days-off calculation usesgapminusone. Histories reset byseason; missing/invalidteam IDs and ambiguousneutral strings failclosed. NFL features explicitly describe previous completed-game contributors and do not claim the future starting QB/lineup. Counts remain 272 NFL/764 CFB games. Fifteen mutation/guard tests pass, including seasonreset, partial history, unknownbooleans and invalid IDs.

## Date-only event semantics correction

The acquired CFBstart_date field contains calendar dates, not timezone-aware kickoff timestamps. Exact event timestamp completeness is **0%**. Event_time remainsnull; no midnight timestamp is asserted as kickoff. Existing feature arithmetic is limited to strictly earlier provider calendar dates, not an exact UTC/as-of guarantee. Any precise PIT evaluation requires an authoritative aware kickoff join and separate availability evidence. Rawbytes/features_v4 remainimmutable; evidence/football/cfb_time_semantics.json is the canonical interpretation sidecar.

## Additional advanced free-source acquisition

A substantive unauthenticated Sports Dataverse/cfbfast R advanced-passing route succeeded: adv_passing_2024.csv 831904 bytes/2951 passer-game rows, plus cfb_schedules_2024.csv.gz 102646 bytes/3801 schedule rows. Unlike the matchup-line archive's date-only field, this separate schedule has timezone-aware starts. Exact ordered team-ID joins accept 2938 passing rows and reject 13 invalid/zero-attempt rows explicitly. Built 1528 team-game feature rows covering 764 targets/134 teams with previous-three-game completion/dropback/sack counts and provider EPA/CPOE;95.09% nonmissing,4.91% initial/absent-history missingness. Local Parquet/source hashes are in evidence/football/cfb_advanced_manifest.json, under /workspace/bp-phase2b-data/football/cfb_advanced_v1.

No stablepasser ID is supplied, so these are **team QB-contributor aggregates**, never guessed player identities or the target actual starter. EPA/CPOEmodelversion/trainingvintage is unknown: only limited retrospective development diagnostics(B), not demonstrable historical PIT estimates or independent accuracy evidence. Publication completeness remains 0%; aware event starts do not prove sourcearrival. The earlier date-only sidecar remains correct for its separate source. 2024 overlaps priorresearch; this is newly validated advancedfamily integration, not new independentholdoutgames.

A bounded public cfb-data PBP release-tag probe returned 404; no oversizedblinddownload or accessbypass followed. Cached rawlicense/source concerns persist; no rawredistribution. Seventeen safeguard tests pass; target/futurepassing perturbation and invalidteam IDmutations tested. No model fitting or holdout tuning.

## Advancedpassing v 2 correctness correction

Inspection of all 13 initiallyrejected rows found Comp 0,Att 0,Sck 1–2 and negative EPA: legitimate sack-only passing appearances. Newcache-onlycfb_advanced_v2 retains all 2951 rows and includes their negatives/sacks. CPOE rows withzeroattemptweight do not affect weightedmean; unknown EPA is not replacedbyzero. Genuineinvalidsource rows taint the entire affected team-game, retained asunknownqualitysentinel so partialsums cannot appearcomplete. Exactduplicaterows reject, ambiguousnames are not resolved into guessedplayers, and naive/date-only scheduleclocks reject rather than being localizedto UTC.

Tablecounts/missingness remain 1528 rows/764 games,95.09% nonmissing; changedfeaturecounts/maxdeltas are in cfb_advanced_v2_correction.json. Twenty-twofootballguards pass. Sourcepublication/modelvintage limits remain, no accuracy/model evaluationperformed.
