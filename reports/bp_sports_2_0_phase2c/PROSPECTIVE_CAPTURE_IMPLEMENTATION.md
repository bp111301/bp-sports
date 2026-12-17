# Prospective source capture implementation

Phase 2C implements **manual, isolated source observation capture** for all five sports. Nothing runs on a schedule, writes public forecasts, calls a prediction model, or activates shadow testing.

## Implemented and independently exercised

The source adapters normalize official NHL schedule/current-roster responses and ESPN NFL, CFB, NBA and CBB event/current-roster responses. Each observation records exact provider IDs, source URL, raw SHA-256, actual first-observed/acquisition clocks, source/transform versions, quality and identity status. Game IDs are present for event observations; directory rosters are explicitly team-level observations with no game ID. “Verified identity” here means an exact identity within the named provider namespace, not a cross-provider or production-player mapping. Roster team identity is derived from the explicit provider request route and checked against a response team ID when supplied; responses without an echoed team ID do not independently prove team membership. Such directory records remain limited quality and are not game-roster eligibility evidence.

The live bounded smoke made ten initial source requests. Eight ESPN requests succeeded: NFL one game plus one roster, NBA three games plus one roster, CBB 15 games plus one roster, and CFB an empty current-day slate plus one roster. Empty CFB events are reported as zero, not missing games or invented observations. These are samples, not sport-wide coverage claims.

The initial two NHL requests stopped safely at redirects. That failure remains in `evidence/capture/live_smoke_v1.json`. A separate recovery explicitly permitted **only the same official `api-web.nhle.com` host**, resolving `/schedule/now` to `/schedule/2026-12-16` and `/roster/DET/current` to `/roster/DET/20262027`. The recovery captured 54 NHL schedule observations and one directory roster; details and actual source hashes are retained in `nhl_recovery_v1.json`. No cross-provider or unrestricted redirect was permitted.

The canonical v2 isolated store contains **78 immutable observations**. During review, the normalized raw-ID field was corrected to preserve the exact provider numeric ID rather than a namespaced canonical key. The original v1 store and evidence remain intact. Version 2 was rebuilt exclusively from retained, hash-verified raw payloads without network requests, and its normalization clocks were not backdated. `normalization_v2.json` records this correction. Every identical replay produced zero semantic changes, with the SQLite file hash unchanged. Current observations have null publication clocks; the API's dates, season labels, ETags and HTTP metadata are not treated as original publication evidence. Raw bytes and HTTP receipts remain outside Git at `/workspace/bp-phase2c-data/capture_v1`; the canonical normalized store is `/workspace/bp-phase2c-data/capture_v2/store`.

## Immutable storage and revisions

The collectors reuse Phase 2B's tested content-addressed raw store, append-only SQLite observation history, semantic deduplication, and previous-value/previous-observation chains. Clock-only polling metadata and changed source URLs do not create semantic transitions. Distinct raw payload hashes and receipt metadata are retained separately. Stored observations replay without updating original clocks. Update/delete database triggers prevent mutation.

A controlled fixture demonstrated a schedule-state correction appending a previous/new-value chain. **No actual live correction or injury transition occurred in the smoke**, so operational revision handling is tested, not established as an observed provider revision rate.

## Announcement and advanced-input limitations

A guarded manual structured-receipt intake covers goalie projections/confirmations, injury and availability states, lineup announcements, quarterback/OL announcements, coaching changes and postseason availability as a schema. It rejects missing identity/game/evidence references, observations after game start, postgame participant semantics, unsupported publication claims and future publication clocks. Injury labels have no invented availability probability. Identity and announcement evidence references remain in the normalized value.

**This intake is fixture-tested only. Its records remain unverified**, even when evidence strings are supplied; schema validation does not independently authenticate those claims. No live timestamped starting-goalie, injury-transition, inactive, lineup, opt-out, coaching-change or archived weather-forecast collector was verified here. Advanced team-statistic publication and historical arena-affiliation observations also require permitted source-specific adapters and evidence review. Provider directory membership cannot stand in for an announced game roster, expected rotation, healthy status or confirmed starter.

The NHL/ESPN event feeds expose event availability and support later observed source revisions, but these do not establish advanced-statistic publication times or player availability. CBB provider venue IDs and neutral labels are stored as source observations; verified true-neutral classification remains `unknown` without dated affiliation evidence.

## Disabled operation proposal

`research/phase2c_20261217/capture/disabled_schedule_proposal_v1.json` has `enabled: false`, resides outside `.github/workflows`, and proposes event polling every 30 minutes, directory rosters every six hours, and reviewed announcements every ten minutes only after suitable sources exist. These intervals are proposals, not activated jobs. The single-shot CLI is:

```sh
python -m research.phase2c_20261217.capture.poll --manual --sport NHL --kind events --root /workspace/APPROVED_ISOLATED_CAPTURE_ROOT
```

Roster polls additionally require an explicit provider team ID (NHL three-letter abbreviation or exact numeric ESPN team ID). The CLI performs one bounded fetch, stores/replays observations and exits. Requests use 1.5 MB maximum payloads, 15-second timeouts, HTTPS, reviewed host families and safe stops on 401/403/429. No retry loop, paid source, authentication bypass or background process was introduced.

Current event/directory collectors are **technical candidates for owner-approved limited capture**, not ready for unattended activation on approval alone. Ongoing usage/licensing review, explicit team scope, durable isolated storage/retention, freshness expectations, and low-churn operational alerting are prerequisites. Player/goalie/roster-driven shadow candidates additionally need verified game mapping, announcement semantics and reliable pre-cutoff observation history. Public technical access does not grant redistribution or commercial rights.

The provisional storage proposal is 0.1–2 GB/month depending on source sizes and changes; measure actual usage before activation. Raw content hashes and unchanged semantic states deduplicate. The local smoke measured its actual byte footprint in `final_validation_v3.json`; raw provider bodies are excluded from the shareable review packet.

## Verification

Eight deterministic capture tests passed. They cover exact event orientation, duplicate identity rejection, unknown venue classification, directory-versus-game-roster semantics, no status-probability imputation, postgame starter rejection, publication evidence, immutable transition chains and deduplication, and rejection of current receipts at historical cutoffs. Live tests additionally validated all five source families, actual acquisition receipts, 78 stored observations and unchanged replay database hashes.

Capture outputs are source observations, not predictions or prospective qualification results. No owner-approved activation, production change or model promotion occurred.
