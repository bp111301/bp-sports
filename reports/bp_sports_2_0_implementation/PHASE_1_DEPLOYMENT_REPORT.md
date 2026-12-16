# Phase 1 controlled production deployment report

Verified checkpoint: 2026-12-16 UTC. Phase 1 implementation is deployed and independently checked. Phase 2 model development has **not** started. This report supersedes pre-approval statements in the earlier implementation checkpoints; evidence is bounded to the times and sampled events recorded below.

## Merged implementation and latest-head checks

PR38 was merged into its intended NHL research branch **before** PR39. Main was refreshed/revalidated against automated production writes before merging. Normal merge APIs used expected-head guards; no failed check or branch protection was bypassed. Subsequent genuine rollout defects were repaired in separately checked PRs.

| PR | Target | Approved head SHA | Merge SHA | Latest-head CI |
| --- | --- | --- | --- | --- |
| [38](https://github.com/bp111301/bp-sports/pull/38) | nhl-v1-research | e55838c3f206b42b2abfb476e0b22fcf08d58108 | 71d183cc92c0a6c29e12fbafa3fc896bdb4688a3 | 49699165539 success |
| [39](https://github.com/bp111301/bp-sports/pull/39) | main | a739ebe3cefdd7eee1bdb7b7742115b28b1c4759 | 6807dec036e6af30eb86acaac333c97e381c5068 | 49702323010 success |
| [40](https://github.com/bp111301/bp-sports/pull/40) | main | 3d42b9f71810f1d91e35ed1fae80bcb59d41c243 | f83afc735f47e9bd14afb2d4de8514ee532ac99f | 49704610516 success |
| [41](https://github.com/bp111301/bp-sports/pull/41) | main | d5d2d077461c5f30f2fa4dec36a226f342a7d807 | 7eac079578ab6a645567264bae0ecbd9cba61682 | 49705885578 success |
| [42](https://github.com/bp111301/bp-sports/pull/42) | main | 3105c4bf6e4f9bf286315f782ec30ee8cee691f0 | 4751285aea986aa8805dc4fcb59aedb42ccf74d4 | 49708528573 success |

GitHub check-policy/settings inspection returned403. All reported latest-head checks passed; server-side normal merge enforcement remained active. This is not a claim to have enumerated inaccessible required-check configuration.

## Production rollout and provenance

The existing architecture remains: Streamlit Community Cloud runs `main` / `app.py`, with existing GitHub Actions and research branches supplying forecasts, scores and artifacts. The existing app was rebooted through its authenticated owner interface, not replaced. The authenticated reboot observation reported a healthy app after about35seconds. Later merges updated the same app, and public browser reloads independently verified the final implementation.

- [Live dashboard](https://bp-sports-xx4tsbjuc6pqeowzcfrfro.streamlit.app/)
- Actual hosted checkout observed: `4751285aea986aa8805dc4fcb59aedb42ccf74d4`.
- Approved and hosted application source SHA256: `a1a5f72b1f74b11eeda1e8a222a347986c095b320b024d0f0dbdb608cd5faa53`.
- Fingerprint covers sorted root Python source files (filename and contents), not mutable data or model weights. Three independent width sessions matched it. Subsequent data-only/report-only commits can legitimately change checkout SHA without changing this fingerprint.
- Actual hosted runtime: Python3.14.11, Streamlit1.66.1, pandas3.1.2. CI/local full regression used Python3.12/pandas2.2.3; the full suite was **not** run inside the hosted container. Frozen producer runtime pins were preserved.

Evidence: [runtime.json](deployment_evidence/live_ui/runtime.json), [runtime_expected.json](deployment_evidence/runtime_expected.json). The owner management/log view did not expose a usable commit view; public runtime provenance supplied the independent revision proof.

## Regression and preservation gates

- Final full main regression: **358 passed**,9 nonblocking warnings; latest code PR42 CI also passed358.
- Confidence/research regression: **42 passed**.
- Focused backend revision/persistence/correction regression:64 passed; focused UI regression20 passed during final refinement.
- Lean correction CI dependencies only (`pytest`, `requests`, no pandas): **12 passed**. This directly covers the initially failing correction test fixture.
- Pre-deployment implementation hash manifest:233 protected files unchanged. Post-deployment semantic preservation uses the broader six-branch baseline, allowing legitimate operational appends/grade fields.
- Final cross-branch comparison: **325 frozen model/evaluation artifact entries unchanged; all25 tracked ledger paths preserved; four append-only receipt histories retain original byte prefixes; zero preservation errors**. Counts include inherited copies across branches and are not unique matchup counts.
- Final preservation snapshot captured `2026-12-16T03:18:44.686332+00:00`, main `a6c93300452f43a807c032b4ce58064b991af447`. All six branch refs were explicitly fetched, avoiding the repository's main-only default fetch refspec.
- Legitimate increases include NFL raw ledger3085→3133, NHL1503→1515, CBB2991→3038 and CBB paired1894→1937. Original forecast values, identities and capture evidence remain preserved. These are observations, not frozen future counts.
- Final code diffs were reviewed for model, historical evaluation, saved prediction and production configuration scope. New reliability sidecars and derivative artifacts are deliberate; no frozen bundle/spec/evaluation was replaced. Existing workflow schedules and model runtime pins remain; reviewed trigger/concurrency changes are described below.

Evidence: [preservation/after.json](deployment_evidence/preservation/after.json), baseline and verifier beside it; [main tests](deployment_evidence/main_tests_final.txt), [research tests](deployment_evidence/research_tests_final.txt), [lean tests](deployment_evidence/lean_tests_final.txt).

## Controlled production workflow smoke tests

Run IDs below link through `https://github.com/bp111301/bp-sports/actions/runs/<id>`. Exact source SHAs and conclusions are retained in [workflows/runs.json](deployment_evidence/workflows/runs.json).

| Area | Production run | Result / observation |
| --- | --- | --- |
| NFL generation | 49702532947; final4751285 smoke49708786418 | success; current existing producer and revision capture run |
| CFB generation | 49702532980 | success; unsupported bowls excluded from supported-input gate; no invented bowl predictions |
| NBA generation | 49702532978 | success, including existing injury shadow |
| NHL generation | 49702532957 | success, experimental ledger retained; unreliable confidence flagged |
| CBB generation | 49702532955 | success, including existing frozen challenger capture |
| Five-sport final checking | 49702654388,49706395723,49707512212,49708229809 | success; all five sport jobs checked |
| NHL historical protection | 49702103256 | success; read-only preservation execution |
| Scores | 49706221158; final4751285 smoke49708786664 | success |
| Coverage / revision registry | 49706237211 | success after canonical replay repair |
| Official corrections | 49706232270 | success after lean-fixture and queue repair |
| Confidence research | 49704922980 | success, retaining explicit unresolved identity/start reviews |
| Matchup previews | 49707111740 | success; remote index and partitions validated |

The final verification evidence contains32 selected runs, including the original failures rather than hiding them. This is a controlled smoke set, not an assertion that every scheduled workflow in repository history is green.

### Failures found and repaired

1. Confidence collection49702532928: unsupported postseason rows and a genuine legacy Indiana/UCLA identity conflict. Bowl scope was corrected; only the exact independently evidenced historical forecast was quarantined, with original grader rejection retained. Unknown/new identity conflicts still fail. No team swaps, guessed feature ownership or fabricated settlement.
2. Corrections49703017958: a test fixture imported pandas in a deliberately lean requests-only job. Fixture fixed and verified in a no-pandas environment. A later cancelled correction49704977178 exposed contention with the NFL writer queue; a dedicated serialized correction group and bounded push retries resolved it.
3. Scores49704692619: a valid empty supported CFB slate hid the archive and triggered unavailable-state handling. Detailed CFB now retains historical ledger access and honest empty/unsupported states; subsequent score runs passed.
4. Production replay treated repeated consistent NFL saved captures as identity conflicts. Canonical earliest originals plus validated later observations are now accepted without rewriting either original source rows or saved probabilities. Contradictory same-capture forecasts still fail closed.
5. A production summary-only change was floating-point ULP noise, not a new grade. Only derived accuracy/Brier/log-loss comparisons tolerate1e-14; raw forecast values, counts and evidence remain exact. Timestamp-only polling writes remain suppressed.
6. Hosted390px Detailed CFB confidence text clipped14px. PR42 scopes wrapping to textual confidence states. Actual final CFB and NHL status panels now have equal client/scroll width and no clipped content.

Report-only pushes no longer trigger the NFL producer. Scheduled/manual/code-triggered generation and workflow schedules remain. Repeated five-sport checks passed; no persistent unexpected failure remains among the final critical smoke runs. The long-running watchdog overlaps its existing two-hour trigger and was not awaited for its entire multi-hour lifetime.

## Production behavior and dashboard checks

[Browser summary](deployment_evidence/live_ui/SUMMARY.json), [initial sweep](deployment_evidence/live_ui/dashboard.json), [targeted rechecks](deployment_evidence/live_ui/focused.json), [final phone status geometry](deployment_evidence/live_ui/status-hosted.json), [corrected cards](deployment_evidence/live_ui/corrections.json).

- All five sports were exercised at390px phone,768px iPad and1440px desktop, compact and Detailed:30 board views. No browser/Streamlit exceptions or document horizontal overflow were observed. The one original phone confidence clipping defect was fixed and rechecked on the final hosted code. Local actual-data phone checks also passed.
- Initial CFB phone capture preceded feed population, and the initial NHL desktop dialog exceeded a10second harness wait. Targeted actual-game rechecks passed for both; these original limitations remain visible in evidence.
- Matchup analysis persisted through a6.5second observation window, with forecast history/freshness labels, and targeted dialogs closed with X. This does not prove arbitrary-duration or every historical-dialog behavior.
- NHL audited extreme/missing-feature/source cases show `Prediction under review` or `Limited data`; saved raw forecasts remain intact and percentages are suppressed where unreliable.
- CFB bowl/postseason games display unsupported reasons. No supported future regular-season CFB games were available to demand a fresh prediction in this observation window. Valid historical records remain accessible.
- Supported NFL/NBA/CBB events have predictions or per-event actionable review/blocked reasons in the bounded coverage registry. This is not a claim of100% all-season coverage or retroactive recovery of missing forecasts.
- All six known official correction cards were inspected on the public app: NBA401910103110–122; CBB401909694113–69,401921808100–57,40191796283–81,401913528108–86,40191921357–69. `Official score correction · saved grading unchanged` is visible. The original six winners and grading records were not overwritten.
- Indiana/UCLA401869534 visibly remains `Historical prediction under review`; its original grader rejects the exact disputed paired forecast and no new paired settlement was created. The preserved primary saved result may still appear separately; this does not resolve the paired research identity dispute. Verified final score/context is unavailable for that historical dialog, which says so explicitly rather than inventing a recap.
- Forecast lineage validation: NFL32 events (16 reconstructed originals +16 observed pregame captures,16 games with multiple captures), NBA14 and CBB331 observed predictions. Event hashes/unique captures and kickoff constraints passed. CFB/NHL have no accepted new history in this snapshot because scope/input review blocks acceptance; old saved records remain intact. Missing historic receipts are not retrospectively presented as observed closings. See [lineage validation](deployment_evidence/lineage_validation.json).
- Unchanged polling is tested for100 repetitions per supported persistence fixture, with zero timestamp-only Git changes. Repeated live grading runs succeeded. In run49708229809 the CFB/NBA/NHL/CBB save-step logs show preservation validation and no commit output; NFL job success was independently confirmed, but its save-step log was unavailable in the downloaded output, so a live NFL no-op is not independently proven by that log. See [grading observation](deployment_evidence/grading_noop_observation.json). Any legitimate newly appended forecast/result can still create a commit. The proof is not a promise that production never commits again.

## Matchup preview index and remote artifacts

Production workflow49707111740 published derivative artifacts in commit `31a1d7e3a36c4a52f837add0127048658c021cd6`. Validated index: **2399 games**,462051bytes below2MiB limit; maximum game payload9140bytes below256KiB. Every locally published content hash passed; independently fetched one remote partition per sport and verified bytes/hash. Index generation time: `2026-12-16T03:06:48.332485+00:00`.

The dashboard displays remote source, last successful context refresh, and cache information (up to120seconds); unavailable or failed event validation remains explicit. Forecast confidence is not upgraded by narrative context. This verifies sampled remote retrieval and freshness presentation, not independent truth of every statistic in every artifact. Evidence: [artifact validation](deployment_evidence/artifacts/validation.json).

## Remaining risks and owner-only/unavailable verification

- **Unresolved source evidence:** Indiana/UCLA feature ownership; CBB401920567 changed opponents and401929280 neutral/orientation; historical start reviews remain blocked/reviewed. Only authoritative evidence can clear these. No owner feature approval was assumed.
- **NHL model quality:** confidence suppression protects presentation; it does not repair a compromised frozen model or recover missing original features. Existing experimental labels remain.
- **Permissions/security:** branch policy, Actions owner settings and Dependabot/security inventory APIs returned403. Owner settings were not altered, and no vulnerability-clean claim is made. Hosted admin logs did not supply a usable commit view; source fingerprint independently verifies the implementation.
- **Observation limits:** email inbox/delivery/notification settings were not inspected. Short green smoke windows cannot establish sustained notification rate, no future failures, or continuous weekend uptime. Known old failed/cancelled runs still exist and may already have emailed.
- **Concurrent writers:** bounded retries and separate correction serialization reduce contention, but cannot guarantee no future race. All preservation comparisons are timestamped snapshots; new legitimate appends are expected afterward.
- **Runtime parity:** actual Cloud Python3.14/pandas3.1 differs from full-suite CI/local runtime. Public flows passed; full-suite hosted execution unavailable. Existing nonblocking pandas/Streamlit deprecation warnings remain.
- **Storage/lifecycle:** content-addressed preview files accumulate; a future reviewed retention policy is needed. Historical forecast gaps remain gaps, and bounded registry horizons do not establish complete retrospective coverage.

## Rollback readiness

No integrity regression required rollback. The [rollback plan](ROLLBACK_PLAN.md) remains available. For a critical regression, create a reviewed code-only revert of the affected implementation/fix commits on current main, preserving **all** new legitimate forecasts, grades, correction/revision events and append-only receipts created after deployment. Do not hard-reset main, restore an old complete data tree, change frozen weights, or truncate histories. Revalidate current original-record preservation against the baseline and the pre-rollback latest snapshot, CI, all-five-sport smoke and hosted source fingerprint. Isolate a failing new workflow by reviewed configuration change if necessary; retain existing live polling/grading. Rollback was documented/reviewed, not destructively rehearsed against production.

## Phase 2 readiness assessment

**Phase 1 rollout complete with explicit residual limitations.** Production now has preservation gates, visible scope/input reviews, durable revision/correction provenance, bounded remote previews and checked responsive presentation. Phase 2 can be scoped separately after owner review; model development is **not started or implicitly approved**. Unresolved NHL/CFB/CBB data ownership and hosted runtime/security gaps must be inputs to that decision. No accuracy uplift is claimed from infrastructure stabilization.
