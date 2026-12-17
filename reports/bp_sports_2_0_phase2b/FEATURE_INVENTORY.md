# Feature inventory

Canonical family inventory, source IDs/URL s, available vsblocked scope, exact source/transform hashes, missingness, time classes and live/research constraints are in evidence/consolidated_v3/feature_readiness.json/CSV, sport_comparison, dataset_manifests and feature_missingness_distributions. Fine-grained definitions/source manifests remain under each sport directory and source adapters.

Actualnewfamilies: NHL prior geometry/manpower and rawgoalieprofiles; NBA priorplayer minutes/usage and testable replacement-minute algebra; NFL prior QBcounts/EPA and OLparticipant continuity; CFB awareteam QBpassing/counts plus constrained model-derived diagnostics; CBB prior possessions/unadjusted efficiency and stricter venue consistency. None is shown to improve model accuracy here.

Blocked/proposed: NHL x G/GSAx and timestamped goalie announcements; NBA lineups/injury-to-ID transitions/expected minutes/playerimpact; NFL lineinjuries/starter confirmations/forecastweather; CFB upcoming QBownership/opt-outs/rosters/bowlmodel; CBB verified historicalarena affiliations/returning production/transfer/lineup continuity and complete opponent adjustment. Do not turn missingness into arbitrary 0 or infer a new actual starter from a completed box.

Numerical missingness applies to declared source/feature cohort only. Source coverage, canonical ID scope, provider-type scope, game-type/classification, date precision and publication completeness are separate dimensions. Zero duplicate/IDconflicts within the accepted payloads is not proof that all historical teams/schedules are covered. Rawsource distribution/licensing and source model-vintage caveats apply to every dependent family.
