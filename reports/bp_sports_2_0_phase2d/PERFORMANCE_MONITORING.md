# Research performance monitoring

`research/phase2d_20261217/monitoring.py` implements read-only summaries over the isolated registry's `export_snapshot()` interface. It neither generates predictions nor grades games, captures sources, activates cohorts, or writes public accuracy records. The interface is:

```python
build_report(snapshot, cohort_id, as_of, control_cohort_id=None,
             cutoff_minutes_before_start=60, minimum_sample=1000, max_control_creation_gap_seconds=300)
write_report(report, NEW_OUTPUT_DIRECTORY)
```

The default minimum sample is only a preliminary reporting label. It is not a power calculation, qualification threshold or permission to activate a candidate. A separately locked evaluation protocol supplies its actual requirements.

## Coverage and time windows

Every registered eligible game remains visible. Games enter the due denominator at the explicit expected cutoff, or the scheduled start minus the declared cutoff interval. Not-yet-due games are reported separately as pending. Missing schedules remain visible as unknown and are retained in the due denominator using their eligibility receipt time; they are not silently excluded. Reports distinguish predicted games, prediction revision records, currently blocked games, ever-blocked games, missing games and graded games. An earlier block followed by a valid prediction remains an ever-blocked event without double-counting current blocked coverage.

Daily and ISO-week summaries use UTC expected-cutoff dates. Rolling seven-day and 30-day views use exact cutoff timestamps relative to `as_of`; cumulative includes all due eligible games. The report records this policy. Prediction creation, schedule observation, source first-observed and grading clocks later than the requested report time cannot enter the view. Directory/schedule facts do not become availability evidence.

## Forecast and result semantics

Initial means the immutable revision-zero prediction; closing means the last valid recorded pregame revision. Neither forecast is overwritten. Reporting joins the latest source-provenanced final grade known at the report cutoff, matching canonical game and ordered team identity. An official correction changes the derived current summary while older `as_of` views preserve the earlier known result. Live results, unresolved/tied finals and identity mismatches remain ungraded with explicit reasons.

Candidate/control pairing requires the identical canonical game, ordered teams and normalized cutoff timestamp. Actual candidate/control creation times must also differ by at most 300 seconds by default, as required by the locked protocol. A shared cutoff label alone is insufficient. No nearest-time forecast is invented. Missing or ambiguous same-cutoff controls remain unmatched and visible. Fixture and operational-testing cohorts cannot be mixed. Model identifiers, versions and artifact hashes must match the locked cohort; invalid input state, unsupported missingness, invalid probabilities, post-start cutoffs, opponent changes or future source knowledge are excluded as invalid records while the game remains in the eligible denominator.

## Reported performance

Each view includes raw initial and closing wins/losses, accuracy, Brier score, log loss, ten-bin probability ECE, reliability counts and confidence buckets. Separately validated calibrated probabilities have explicit subset sample sizes rather than being silently substituted for missing raw forecasts. Exact zero-probability errors are reported as infinite-loss counts and null finite log loss, not hidden by arbitrary confidence caps.

Initial-to-closing helpful/harmful winner flips and paired-control helpful/harmful flips are separate. Paired accuracy/Brier differences have deterministic UTC-week block bootstrap intervals. Conditional Wilson accuracy/bucket intervals are descriptive; repeated teams, few week clusters, multiple exploratory views and interim looks remain limitations. Small samples are labeled preliminary, and fewer than ten bootstrap week clusters trigger an explicit warning. These summaries are not a sequentially valid stopping rule and cannot confer model superiority or qualification.

Receipt age measures prediction creation minus source first observation. Actual feature age is reported only when an explicit effective/event timestamp is available. Receipt age cannot prove a statistic's freshness; unknown feature freshness stays unknown. Source/inference failures use explicit block failure classes, rather than guessing from a missing forecast.

## Local verification and artifacts

**19 deterministic tests passed.** They cover coverage denominators, pending/missing/blocked states, exact-cutoff controls, official corrections and historical `as_of` replay, final-only grading, initial/closing flips, all future source knowledge clocks (first-observed, acquisition, publication and revision aliases), creation-time comparability, temporal windows, fixture isolation, infinite probability loss, immutable output directories and registry-to-report integration.

The bounded smoke uses an actual isolated fixture registry at `/workspace/bp-phase2d-data/monitoring_fixture_v2/fixture.sqlite`. Eight fixture games are registered, seven are due, five have predictions, one is blocked, one is missing and one is not yet due. Five games have synthetic final results, including one synthetic official correction. Both initial and closing comparisons match five fixture controls. The database hash is unchanged after exporting and reporting. These are **synthetic verification records, not prospective model predictions or evidence of accuracy**.

Canonical evidence: `evidence/monitoring/v2/smoke_validation_v1.json`, `v2/fixture_snapshot.json`, `v2/reports_v1/report.json` and `v2/reports_v1/summary.csv`. The smoke helper is `monitoring_smoke.py`; it refuses existing output paths. No continuous collection, hosted reporting deployment, approved active candidate or real prospective outcome was verified.

Version 2 adds the explicit five-minute actual-creation pairing bound and checks every supported source knowledge clock against prediction creation. Earlier v1 fixture reports remain immutable; their exact source is retained as monitoring_v1_snapshot.py. No model or prospective output changed. Event/effective valid times remain distinct from knowledge clocks and are not fabricated as publication.

## Unchanged-state polling freshness

The read-only `freshness.py` sidecar reports the latest request separately from the last successful validated poll, using immutable poll receipts. It does not reset source success on429/failed requests and excludes receipts after the report cutoff. This is distinct from semantic first-seen age and feature-event age: an unchanged status can be old while its source was just checked. Two tests verify that distinction and receipt tampering; `evidence/monitoring/real_source_freshness_v1.json` records a real current archive readback.

The forecast report's `receipt_age` uses the semantic observation's first-seen clock. Phase3must not label that field as latest poll freshness. Use the sidecar for source-level polling, retain unknown field freshness, and avoid claiming that a successful partial-source poll refreshed every individual feature. No continuous SLO is established by these manual samples.
