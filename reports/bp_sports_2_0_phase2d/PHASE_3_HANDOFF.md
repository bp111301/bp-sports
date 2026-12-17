# Phase 3 reporting handoff

The Phase 2D interfaces let a future dashboard consume read-only research summaries while independent evaluation continues. No public dashboard redesign or Phase 3 implementation was performed in this assignment. Phase 3 requires separate approval and can proceed independently of waiting for future games, provided its data labels and source boundaries remain explicit.

## Structured inputs

The isolated registry exports cohorts, schedule observations, eligible games, immutable prediction/revision records, blocks and append-only grades. `monitoring.build_report(...)` produces schema `phase2d-monitoring-v2`, with JSON and flat CSV summaries. Model ID/version, sport, cohort classification, activation status, report `as_of`, expected-cutoff window policy and qualification disclaimers are top-level fields. Views include cumulative, daily, weekly, rolling seven-day and rolling 30-day summaries.

A dashboard can render season/cohort performance, initial/closing prediction history, confidence buckets, helpful/harmful flips, paired controls, coverage and model version labels. Receipt age and feature freshness are separate; unknown feature age must not appear as freshly verified. Blocks, missing forecasts, ungraded finals and identity warnings should remain visible instead of disappearing from accuracy denominators. Historical season grouping needs an explicit approved cohort scope; this layer does not guess season boundaries from sport names.

Original production forecasts remain authoritative for public production accuracy. Do not append research records to public ledgers or combine research and production totals. If Phase 3 reads frozen production forecasts for comparison, use a separately reviewed read-only adapter with exact canonical identities and comparable cutoffs and actual creation times within the predeclared bound; when a frozen control is unavailable, show unavailable rather than manufacturing a comparison. Research fixture and operational-testing reports must remain visibly classified and must never be marketed as prospective qualification.

## Integration and operational requirements

1. Read an atomically published, hash-validated report snapshot from an approved isolated durable store; do not let Streamlit mutate the research registry.
2. Pin the reporting schema and model/cohort identifiers. Surface missing reports and stale observations with actionable status rather than defaulting to zero or the previous sport's data.
3. Keep source credentials and restricted provider payloads out of browser output and public Git. Display only permitted compact derived facts and provenance appropriate to the source rights.
4. Cache by report content hash and use explicit freshness metadata. Unchanged polling must not create Git commits, duplicate observations or dashboard notification churn.
5. Keep original and closing forecasts distinct, show correction provenance, and preserve historical `as_of` replay when official results change.
6. Treat early results as preliminary. A positive seven-day view is not an authorized qualification stop or promotion decision.

No hosted endpoint, dashboard runtime compatibility, notification delivery or continuous update SLO was independently verified. The completed local fixture registry-to-report test demonstrates interface behavior only. Source activation, NHL shadow activation, future promotion and Phase 3 development remain separate owner decisions.
