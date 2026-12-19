# Phase 3 handoff

Phase 3 can be approved independently of unfinished NHL qualification, using the read-only interfaces prepared in Phases 2D/2E. **No public dashboard design or Phase 3 implementation began here.** Source collection approval, NHL shadow approval, future production promotion and product development remain distinct decisions.

## Read-only data boundaries

Production forecasts and official grading remain the authoritative inputs for public production performance. Existing challengers retain their own version labels and ledgers. Inactive research candidates, operational smoke forecasts, fixture reports and any future approved prospective shadow must remain separate namespaces and accuracy denominators. Do not upgrade an operational smoke to qualification after observing its outcome.

Phase 2D's isolated registry exports immutable originals, revisions, blocks, schedules and final-only correction history. Its monitoring interface exposes daily, weekly, rolling seven/30-day and cumulative performance; initial versus closing forecasts; confidence calibration; helpful/harmful flips; exact same-game/cutoff paired comparisons; and coverage including blocked/missing cases. Controls created more than 300 seconds apart are not silently treated as contemporaneous. All current performance smokes are explicitly synthetic.

Phase 2E's health schema adds collector state, last attempt/success, freshness, source availability, failure streaks, schema/identity conflicts, storage capacity, resource metrics/reporting completeness, deduplication rate and source coverage. Incident transitions distinguish opening, meaningful change, recovery and suspension without repeated unchanged notifications. Unknown metrics remain null, not free usage, healthy availability or perfect coverage.

## Display contract

A future dashboard can consume atomically published, hash-validated summary JSON/CSV/Markdown from approved durable storage. Streamlit must remain a read-only consumer of research state. Cache by content hash; source timestamps and semantic state should not generate unnecessary Git writes or alerts.

Expose model/cohort/schema versions and classification prominently. Separate source polling age, semantic first-seen age, feature-effective age and publication time; unknown publication must remain visibly unknown. A recently attempted failed poll is not a recent successful refresh. A source-level successful poll is not proof that every individual feature or game was refreshed.

Current collection status must come from the activation/deployment report plus observed runner receipts. Code existence or a successful fixture cannot label a collector automatically active. Display blocked data sources and exact readiness gaps; do not hide missing predictions from coverage or mix them into losses without a declared policy. Official score corrections append provenance while preserving original forecasts.

## Integration prerequisites

Before product integration, pin the approved reporting schema, cohort/model identity, source rights and publication path. Verify durable restore and file permissions. Keep credentials and restricted raw provider bodies outside browser output and public Git/artifacts. A future notification feature should consume deduplicated incident transitions, with explicit authorization and bounded delivery; this task sent no external notifications.

No hosted dashboard endpoint, sustained update cadence, source SLO or independent prospective model performance was verified by the health fixtures/readback. Once separately approved, Phase 3 may proceed with production records and safe read-only status interfaces while research collection or future qualification continues. No model promotion is implied.
