# Rollback and rollout plan

**Deployment update (2026-12-16 UTC): Phase1 has since been approved, merged and deployed. Pre-deployment status below is historical. See [PHASE_1_DEPLOYMENT_REPORT.md](PHASE_1_DEPLOYMENT_REPORT.md) for final358-test CI, production verification, preservation evidence and residual risks. Phase2 has not started.**


No deployment occurred; closing the draft PRs leaves production untouched.

After approval, review/merge NHL companion PR #38 and the main implementation PR separately. Verify pinned CI runtimes, preservation checks and test runs. Generate bounded preview partitions through the reviewed workflow, run registry/correction smoke with logs, then check hosted all-five-sport boards/cards/analysis at390/768/1440px. Verify genuine input failures still alert, unsupported bowls do not fail the supported gate, and unchanged checks do not create commits. Owner/API403 issues must remain visible.

If code must be rolled back, use a reviewed revert commit for the relevant checkpoint on a new branch; never hard-reset production or restore an old entire data tree. Keep append-only revision/correction observations and historical research outputs intact. A reader can fall back to the legacy bundled preview with a visible freshness warning. Disable a failing new workflow through a reviewed workflow change while retaining existing live polling and final grading.

For a disputed score/result, append a new reviewed correction or mark review; never erase the first observation or double-count a game. For disputed model inputs, quarantine presentation/generation, preserve the raw forecast and source evidence, and investigate independently. Frozen bundles/specs/weights are not rollback targets.

Rollback acceptance: original baseline protected hashes unchanged where applicable, all-five-sport regression/UI checks pass, no event history truncated, expected operational alerts preserved. Production approval and hosted verification are distinct from local test success.
