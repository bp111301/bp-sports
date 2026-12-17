# NHL shadow readiness

Current event acquisition and isolated frozen-weight inference work in bounded local tests. **The original Phase 2C v4 candidate is not directly current-schema compatible, and no NHL shadow activation is recommended yet.** A separately versioned provider-ID compatibility envelope passes archived parity and one current operational test. It has not been approved or activated.

## Preserved candidate and current identity discrepancy

All four Phase 2C JSON team bundles, the frozen shot logistic weights, original extractor/source, protocol and five local research artifacts passed SHA-256 verification. No weights, calibration, historical predictions or original results were altered or fitted again. Authoritative parent identity is the v4 path plus hash, since its internal JSON label contains older v2 text. The shot-quality bundle remains `e8fd0f2917e8c962179c22f393fcac928968f35d7660c8206f246232024b453d`.

The strict original v4 validator correctly rejected the current league schedule: official 2026–27 sources use Utah provider ID **68**, while the frozen 2024–25 whitelist contains **59**. No 68→59 alias or franchise-history transfer was guessed. `strict_original_failure_v1.json` preserves the failure. `current_identity_v1.json` verifies exactly 32 current provider IDs and unique abbreviations against 14 official weekly catalogue receipts.

The independent envelope `nhl-phase2d-provider-compat-v1-shot_quality+source-guard-v1` retains the frozen estimator, weights, feature arithmetic/order, normalization and season-start 1500 Elo initialization. It accepts 68 as a distinct current-season source identity, and 59 only in the original historical season. Unknown 999 and cross-season identity substitutions reject. The new adapter/source-guard hashes and parent weights are locked in `adapter_manifest_v1.json`. This is a new operational compatibility version, not a refitted challenger or a modification of v4.

## Real current acquisition and inference

Official season metadata declares September 29, 2026 as regular-season start. Thirteen catalogue inputs cover 86 calendar dates and 600 regular-season schedule games, including 550 completed games. The two target teams' five most recent statistically eligible completed games require ten play-by-play payloads. Those contain **831 eligible unblocked attempts**, with all required geometry, manpower, orientation and event-context fields present. A separate current pilot contains 78 eligible attempts; it is not a target feature because its UTC date falls inside the frozen embargo.

The study retained 25 unique new raw response payloads: 14 schedule and 11 PBP, totaling **2,748,175 bytes**. The deterministic code-path HTTP upper bound is 28 including three same-host `schedule/now` redirect hops, under the 30-request/30 MB research budget. This is not a server request log. Raw bodies stay outside Git at `/workspace/bp-phase2d-data/nhl`.

**41 semantic observations** record completed team-shot and goalie-performance facts, distinct from raw payload/game/shot counts. Exact replay creates zero semantic events with unchanged SQLite bytes. Publication clocks remain null. These are observed completed-game goalie performances, never projected/confirmed starter announcements. Current source availability is verified for this bounded sample only.

| Operational test | Recorded value |
|---|---|
| Game | 2026020551, St. Louis at Boston |
| Scheduled start | 2026-12-18T00:00:00Z |
| Actual canonical creation | 2026-12-17T18:47:03.223158+00:00 |
| T-minus-60 cutoff | 2026-12-17T23:00:00+00:00 |
| Candidate raw Boston win probability | 0.65525175 |
| Frozen research-control probability | 0.62524653 |
| Constant baseline | 0.5 |
| Matched frozen production forecast | Unavailable in this same-cutoff study |
| Calibrated output | Not applied; Phase 2C Platt failed |
| Frozen inference time | 1.229 ms for candidate plus control |
| Entire feature/replay/inference audit | 0.621 seconds |
| Peak process RSS | 206,596 KiB; local audit process, not hosting requirement |

This is **operational testing, excluded from qualification and public totals**. The earlier actual 18:39 record remains unchanged. The canonical repeat adds explicit raw-dictionary binding and actual first-seen as-of audit; probabilities are identical, not selected based on outcomes. All 41 semantic clocks preceded even the first smoke. No publication or creation time was backdated. The unapproved qualification cohort has not started and neither test is prospectively graded here.

## Probability and missingness behavior

The current candidate/control outputs are finite and moderate, all eight required inputs are present, and none lies outside its historical training range. Raw arithmetic was not capped or recalibrated. This passes a bounded probability sanity check, not prospective calibration or superiority. Historical paired Brier improvement remains inconclusive. The known failed Platt transform is rejected rather than used as a reason to alter raw weights.

Sixteen deterministic tests pass. Required coordinate, orientation, manpower/context, prior-history or receipt gaps block inference rather than invoke unvalidated median substitution. Stale/future receipts, partial API bodies, duplicate events/sort order, invalid identities, changed opponents, postponed targets and late creation block. Known first-event context defaults and known empty-net population exclusions remain exactly as trained. Unknown target goalies do not block this candidate because no starter identity is in its feature set. Strict source blocking still needs full-scope coverage measurement; one successful target cannot establish a 95% coverage claim.

## Gate B decision

Bounded acquisition, exact archived parity, current provider identity, valid timestamps, source binding, candidate/control inference and strict missingness blocking pass. Outstanding candidate-specific requirements are:

1. Full eligible-scope expected coverage and critical-source outage/block rates have not been measured; only one target and ten required prior games were exercised.
2. Continuous freshness/reliability and complete live feature replay are unverified.
3. Approved durable storage/retention/alerting and ongoing provider usage rights remain unresolved.
4. The separately versioned adapter/guard envelope and its prospective protocol require review and owner approval before activation.

Independent prospective superiority is **not** required before shadow testing. Unknown historical publication does not invalidate currently witnessed pre-cutoff sources. Missing confirmed-goalie announcements block goalie-aware variants, not this shot-quality candidate. Gate C remains outside scope: no independent qualification cohort or promotion decision exists.

Canonical readiness is `evidence/nhl/readiness_v3.json`; earlier summary_v2 is preliminary and must not override its candidate-specific gates. Proceed with source/operational preparation, preserve both versions, and request separate collection/shadow decisions only after the corresponding readiness requirements are met. Nothing is scheduled, deployed, promoted or activated.
