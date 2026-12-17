# NHL historical-to-live feature parity

Archived parity passes exactly for the preserved Phase 2C feature contract. Bounded current input construction also passes for the separately versioned current-provider-ID adapter. The original v4 identity whitelist remains blocked by current ID68; this discrepancy is explicit, not silently normalized away.

## Archived and current evidence

Read-only replay revalidated **591 archived PBP games and 48,372 eligible attempts**. The shot extractor returns identical ordered numeric features, with maximum difference 0.0. The new BASE+SQ recurrence matches every archived team feature within 1e-12, including cold-start missingness, delayed ratings, statistical guard days and previous-schedule rest. Saved candidate/control game probabilities and frozen logistic shot predictions replay within 1e-12. No estimator was fit or applied backward before its original allowed scoring date.

Current official inputs cover ten required completed games and 831 eligible attempts. Required feature missingness is zero in this sample. Official raw IDs, final status, start time, ordered teams and final scores agree between PBP and schedule. Current inputs are bound to exact content-addressed acquired raw JSON, not merely to a hash of some unrelated file. Every acquired input and relevant normalized observation predates actual prediction creation. Publication clocks remain unknown.

The initial stricter source-binding implementation compared a target only with the last overlapping catalogue's complete display object. Broadcast/odds metadata differed even though all model-relevant fields agreed. `guard_failure_v1.json` preserves that failure. The corrected guard requires an exact match to one actually acquired target representation and still rejects any disagreement across catalogues in identity, start, status, neutral flag or final score. No features/probabilities changed; no source was refetched. Complete early raw probes are retained locally; compact v2 summaries exclude provider odds/broadcast payloads from Git.

## Contract equivalence

| Input | Frozen definition retained |
|---|---|
| Shot population | goal / shot-on-goal / missed-shot; no blocked attempts or shootouts; both goalies present; valid coordinates/orientation/manpower |
| Distance | feet, hypot from attacking goal at x=±89; actual home defending side and shot-owning team determine sign |
| Angle | degrees, atan2(abs(y), max(abs(goal-x), 0.1)) |
| Shot type | same seven whitelist indicators plus `other`; no goal-only input |
| Context | period capped at four; preceding-event interval capped at30 seconds; first/missing prior context uses the same trained defaults; rebound proxy from preceding same-team attempt within3 seconds |
| Manpower | same four-digit situation code, own/opposing skater ordering and declared population exclusions |
| Shot estimator | identical serialized scale means/scales, coefficients, intercept and input ordering; no calibration |
| Team SQ | difference of last-five eligible team-game means of summed frozen research shot probabilities |
| Rating/history | fixed K20 delayed Elo initialized1500 each supplied season prefix; same55 home offset, zero provider-neutral offset; fixed /400 normalization |
| Rest/form | same prior scheduled-date gap, capped7; same goal-margin and win-rate shrinkage with n+3 |
| Calendar cutoff | whole target UTC date and entire preceding UTC date excluded from statistical updates; prior known schedule dates remain available for rest |
| Knowledge cutoff | separate actual creation time and T-minus-60 gate; raw receipts and semantic first-seen/acquisition must precede actual creation |
| Model input order | elo_diff, rest_diff, b2b_diff, goal_diff5, win_rate5, history_count_diff, neutral, sq_diff |

Same-day source-order ambiguity, incomplete full-season calendar and missing eligible histories block. The current Boston/St. Louis histories have no same-UTC-day ordering ambiguity. The target game's own score, participants, starter and event outcomes do not enter its pregame features. Pure projection scenarios never use actual postgame starters.

## Distribution and runtime findings

Descriptive feature distributions compare the 831 current attempts with 6,915 original shot-training attempts. Names, units, geometry orientation, type encoding and normalization match. Some frequencies/means differ; the largest numerical descriptive KS distance is 0.0739 for `angle`. This is a small, nonrandom recent-team sample, not a calibrated drift test or proof of distribution stability. All eight current game features fall within historical training extrema. Complete summaries are in `current_distribution_v2.json` and `operational_smoke_v3.json`.

The same pinned numpy/pandas/scipy/scikit-learn/pyarrow versions are recorded in `adapter_manifest_v1.json`; no production dependency changes were needed. Candidate plus control inference took 1.229 ms locally; source acquisition and full audit cost are reported separately. This is not a hosted latency SLO. No Streamlit deployment or continuous collection was tested.

## Reproduction and limits

Code: `research/phase2d_20261217/nhl_live.py` preserves the strict original attempt; `nhl_compatible.py` provides a separately versioned exact current-provider-ID boundary; `nhl_guarded.py` binds raw dictionaries and schema; `nhl_run_v2.py` runs bounded archived/current tests; `nhl_finalize.py` performs source-bound replay/as-of audit without network or fitting. `nhl_protocol_v1.json` records the original test scope, and `adapter_manifest_v1.json` independently freezes the compatibility envelope. Existing version outputs refuse overwrite.

Canonical evidence: `archived_parity_v2.json`, `current_identity_v1.json`, `current_acquisition_v2.json`, `current_distribution_v2.json`, `source_binding_audit_v1.json`, `operational_smoke_v3.json`, `readiness_v3.json`, `tests_v1.txt`. Bulk raw/archive/PBP/store artifacts stay local. Sixteen fixture tests pass and real/archived/local inference checks are distinguished explicitly. No current shot sample or operational smoke has been relabeled independent qualification.
