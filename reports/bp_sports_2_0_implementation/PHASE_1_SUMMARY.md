# Phase 1 implementation review

**Deployment update (2026-12-16 UTC): Phase1 has since been approved, merged and deployed. Pre-deployment status below is historical. See [PHASE_1_DEPLOYMENT_REPORT.md](PHASE_1_DEPLOYMENT_REPORT.md) for final358-test CI, production verification, preservation evidence and residual risks. Phase2 has not started.**


Status: implemented on `implementation/bp-sports-2-phase1` for review. **Not merged or deployed.** This phase adds safeguards and infrastructure; it does not improve frozen model accuracy or promote a challenger.

| Issue | Implementation outcome | Limit / verification |
|---|---|---|
| NHL inflated/unverifiable confidence | Fixed presentation gate: missing PP/features, invalid identities/provenance, documented incidents and audited extremes hide the percentage; raw forecasts retained | New NHL modeling is Phase 2; unavailable feature receipts remain limited/under review |
| CFB postseason false failures | Fixed frozen-scope classification and supported-only coverage gate | Bowls visible as unsupported; no bowl forecast invented |
| Indiana–UCLA / feature orientation | Quarantined with canonical IDs, ordered names, independent schedule and archived identity checks | Upstream feature ownership unresolved; no guessed sign flips |
| Historical NHL evaluation overwrite | Versioned disposable research runner and immutable publication guard; both eleven-file versions documented | Research branch protection requires companion PR #38; previous overwrite is not silently restored |
| Timestamp-only grading/health writes | Semantic persistence in final checks, CFB settlement, confidence reports and score archive | 100 checks each NFL/CFB/NBA yield no Git changes; polling retained |
| Repeated final grading | Existing immutable settlement behavior retained and regression tested | Concurrent main writers/rebase conflicts remain an operational risk |
| Six outdated official score pairs | Reverified six sidecar corrections, derived display, append-only future reconciliation | Winners/counts unchanged; winner-changing corrections require manual review |
| CBB401920567 changed opponents | Explicit identity review; different pair cannot be graded | Official LMU/Morgan differs from saved Morgan/Towson; owner/upstream resolution needed |
| Oversized matchup previews | Content-addressed index + selected-game retrieval, SHA256/size validation and visible fallback/freshness | New remote artifacts and hosted retrieval require approved merge/job/deployment |
| All-five-sport coverage | Independent schedule matching, scope/identity validation, explicit missing/blocked/final/grading states | Unknown identities/scope do not become trustworthy forecasts; horizon is prior two days plus eight current/upcoming days |
| Revision history | Append-only original/revisions/current/closing/result, observed clocks, reconstruction labels and kickoff locks | New collection starts after rollout; historical missing captures cannot be recovered as prospective data |
| Workflow action/dependency risk | Reviewed action refs pinned, model-specific runtimes preserved; registry runtime pinned separately; PR tests separated from forecast generation | No global vulnerability-clean claim; owner permissions and Dependabot APIs returned403 |
| Redundant polling/watchdog | Investigated and documented; semantic writes reduce durable churn | Existing schedules retained; overlapping watchdog still needs a separate operational change |
| Dashboard reliability | Shared compact/detailed NHL labels, CFB scope warnings, corrected scores, history, coverage, analysis freshness | Existing tabs/navigation/cards/team colors/owner controls retained; local verification only |
| Cached imported UI modules | Deployment revision guard bumped and new helpers included in reload chain | Local cold-start browser verification; production reload unverified |

Measured preview experiment: legacy archive18,000,695 bytes for2,389 games; index460,127 + maximum game9,140 =469,267 bytes, **97.4% less** selected-game transfer. Limits:2MiB index/256KiB game; exceeding a bound fails explicitly.

Exact preservation baseline:233 existing model/data/historical-result files,111,017,895 bytes, unchanged SHA256s. New correction/registry outputs are separate derivative paths. See TEST_RESULTS.md and PRESERVATION_VERIFICATION.md for evidence and practical limits.

Review order: companion NHL protection PR #38, main implementation PR #39, then owner-approved deployment and controlled workflow smoke. No production action was taken.
