"""Complete the Phase2B handoff from measured acquisition/test/preservation evidence."""
from pathlib import Path
import json,re,shutil
ROOT=Path(__file__).resolve().parents[2];P=ROOT/'reports/bp_sports_2_0_phase2b';E=P/'evidence';C=E/'consolidated_v3'
def load(p):return json.loads(Path(p).read_text())
def run():
    comparison=load(C/'sport_comparison.json');quality=load(C/'feature_distributions.json');pres=load(E/'production_closing_preservation.json');scope=load(E/'source_scope_and_weather.json');inj=load(E/'football/nfl_injuries_feasibility.json');hashes=load(E/'data_hash_validation.json');core=load(E/'core/actual_contract_integration_v3.json')
    testdir=E/'tests';testdir.mkdir(exist_ok=True)
    for src,name in [('/workspace/phase2b-main-final-tests.log','main_final.txt'),('/workspace/phase2b-legacy-tests.log','legacy_final.txt'),('/workspace/phase2b-core-final-tests.log','core_final.txt')]:shutil.copyfile(src,testdir/name)
    mainlog=(testdir/'main_final.txt').read_text();legacylog=(testdir/'legacy_final.txt').read_text();main=int(re.search(r'(\d+) passed',mainlog).group(1));legacy=int(re.search(r'(\d+) passed',legacylog).group(1));assert main==477 and legacy==46
    clocks=[{'sport':'NHL','source':'canonical prefix PBP','event_clock_complete':1.,'historical_publication_complete':0.,'knowledge_clock':'Actual acquisition/first observation now; not historical publication'},{'sport':'NBA','source':'three player archives','event_clock_complete':1.,'historical_publication_complete':0.,'knowledge_clock':'Actual current acquisition; historical reported-minute/roster caveats'},{'sport':'NFL','source':'trailing-feature table','event_clock_complete':0.,'historical_publication_complete':0.,'knowledge_clock':'Current feature table is calendar-day based; raw schedule has explicit Eastern date/time components for aware reconstruction'},{'sport':'CFB','source':'older matchup-line archive','event_clock_complete':0.,'historical_publication_complete':0.,'knowledge_clock':'Date-only stays null for exact timestamp'},{'sport':'CFB','source':'new advanced passing+aware schedule join','event_clock_complete':1.,'historical_publication_complete':0.,'knowledge_clock':'Aware event clock is not publication proof'},{'sport':'CBB','source':'full-season team boxes and scoreboard sample','event_clock_complete':1.,'historical_publication_complete':0.,'knowledge_clock':'Current observation only; historical affiliation/roster unknown'}]
    (C/'timestamp_completeness.json').write_text(json.dumps(clocks,indent=2)+'\n')
    (P/'DATA_QUALITY_REPORT.md').write_text('''# Data quality findings

All coverage denominators refer to declared source cohorts. No next-game outcomes were used to select features, drop losses, fit models or report accuracy gains. Input distributions, missingness and correlations are development diagnostics only.

| Dataset | Validated size | Main limitations |
| --- | ---: | --- |
| NHL all-team UTC prefix | 591 games / 1,182 team rows | 32 initial-history rows missing (2.71%); no historical publication or starter announcements; prefix only |
| NBA player archives | 96,689 player-game rows / 3,692 games | Prior-minute missingness 5.61–6.06%; original minutes missing 17.9–19.3%; actual participant index is not a pregame roster |
| NFL QB/line features | 544 rows / 272 regular-season games | QB EPA missing 19.49%, prior line retention missing 11.76%; current source/metric vintages unverified |
| NFL injury archive | 6,215 rows / 1,459 GSIS players | 54.48% missing report status means unknown; provider modification/release dates are not original publication receipts |
| CFB team QB histories | 1,528 rows / 764 games | 4.91% initial missingness; no stable individual passer IDs; EPA/CPOE training vintage unverified |
| CBB efficiency | 12,480 rows / 6,240 games | 5.75% prior-efficiency missingness; 717 provider IDs are not verified historical D1 membership |
| CBB venue sample | 500 games | Venue IDs present, but 100% strict classifications unknown without dated authoritative affiliations |

All acquired historical publication completeness is zero. Event clocks are a separate dimension: aware starts are available for NHL, NBA, CBB and the new CFB join; the older CFB source is date-only. NFL trailing tables use source calendar days, while raw schedule date/time components allow explicitly documented aware joins. `timestamp_completeness.json` does not turn dates, report labels, release creation or HTTP Last-Modified into publication time.

Within validated cohorts, known duplicate/ordered-identity/pair/clock conflicts are rejected or explicitly quarantined. This is not independent proof of every upstream field's historical ownership. Indiana/UCLA and the two old CBB cases remain unresolved. Corrections in newly engineered features were material: NBA UTC timing, NHL attacking-net geometry and sparse rest, legitimate CFB sack-only appearances, and CBB fail-closed pair checks. Old versions and correction annotations remain available.

CFB targets include 753 provider-labeled regular FBS matchups and 11 playoff rows. These are separate scope strata; the 11 rows do not expand frozen V1 or justify a bowl model. CBB full archives include provider regular/postseason labels and lower-division opponents; missing historical division/venue evidence must be resolved before a scoped formal comparison.

Per-season/team/month/provider-venue/game-type/cutoff evidence and feature distributions are in `consolidated_v3/` and sport folders. Cold starts, sparse opponent histories, new players, DNP/missing-minute distinctions and unknown venue scope create systematic missingness. Source revision frequency is unknown from single captures; two injury documents are not a verified transition panel. Three-IQR flags do not automatically remove records, and input correlations are not predictive-value evidence.
''')
    (P/'TEST_RESULTS.md').write_text(f'''# Test results

**{main} main tests passed**, with 9 existing nonblocking warnings, in 22.96 seconds. This retains the 388-test Phase 2A baseline and adds 89 Phase 2B guards: core 24, NHL 22, NBA 11, football 22, CBB 10. The configured command is `python -m pytest -q tests/` in an isolated scratch copy.

**{legacy} legacy confidence/research tests passed**, in 2.21 seconds. The expected archived result fixtures were copied unchanged into the scratch runtime paths. Frozen NFL bundle fragments were base64-decoded only inside scratch. No production artifact or historical result was regenerated.

Tests cover as-of knowledge/effective clocks; future corrections; date-only and naive timestamps; target/future/same-day exclusion; transfers/seasons; canonical IDs and team orientation; unknown/confirmed goalie evidence; missing denominators and legitimate zero counts; venue ambiguity; raw hashes; immutable stores; same-clock conflicts; incremental partitions; 100 unchanged polls; 401/403/429 and redirect handling; strong/weak validators; interrupted downloads and safe resume/restart.

Real-source contract integration recorded {core['observations']} facts across five sports. Second unchanged capture added zero events. None was eligible for earlier historical formal cutoffs; {core['after_actual_observation_known_raw_facts']} precisely timed facts became known only after actual capture, and ten older date-only CFB records remained blocked. This tests data contracts, not model forecasts or historical publication claims.

Declared local source/feature integrity: {hashes['declared_references_checked']} references across {hashes['unique_local_files_checked']} unique files passed SHA256 validation. Full historical preservation and tested-source attestation are documented separately. New report/integrity/probe helpers were compiled and exercised directly; the standalone NFL injury probe validated real schema/ID/missingness without altering tested feature functions.

Meaningful failures were resolved rather than bypassed: initial clock-only semantic churn was fixed by separating receipts from state; the first integration stopped on date-only CFB precision instead of inventing midnight; new NHL/NBA/CFB/CBB transforms were corrected and versioned after review. NHL's temporary local intermediate CSV path mistake was restored to exact prior hashes and explicitly annotated. No Phase 2A or production artifact changed.

The planned review PR is stacked on the Phase 2A research branch. Existing automated PR validation is configured for main targets; no scheduled workflow or unrelated CI configuration was added to force a run. Do not mistake local regression evidence for an automatic GitHub check on a different head. No failing check was bypassed and no production merge is authorized.
''')
    p=pres['comparison'];(P/'PRESERVATION_VERIFICATION.md').write_text(f'''# Historical preservation

**Passed.** Fresh six-branch production comparison at `{pres['snapshot']['captured_at_utc']}` preserves all {p['frozen_artifacts_checked']} protected model/evaluation entries, all {len(p['ledger_checks'])} tracked ledger paths and the original append-only receipt prefixes. Legitimate production forecasts and grades added by existing writers remain allowed; no frozen weights, original forecast values or historical evaluations were rewritten. Counts include inherited branch copies.

The isolated Phase 2B branch is based on `7b852356ad21043e5723dc4c62149c835c7aa8fa`. All 3,308 original tracked files are unchanged, including the 195 Phase 2A research/report/test artifacts and failed experiments. Phase 2A baseline manifest v2 adds four test paths missed by the initial literal pathspec; the earlier manifest remains retained, and the whole-tree diff independently protects every original file.

Evidence: production_baseline.json; phase2a_to_current_preservation.json; production_closing_preservation.json; phase2a_preservation_baseline_v2.json; original_tree_and_regression_attestation.json. Existing model-specific runtime pins, app sources, production data paths, grading behavior and workflow schedules are untouched.

New raw and feature data is local outside Git, with immutable payloads, versioned outputs and correction annotations. Earlier new-phase versions remain available. The documented NHL intermediate path mistake affected only a new Phase 2B CSV and was restored byte-for-byte; all original hashes validate. No hidden restoration or invented prediction occurred.

No production or shadow deployment, scheduled capture activation, Phase 2C model training or merge into main occurred. Future work must preserve subsequent legitimate records as well; never reset a production data tree to this snapshot.
''')
    summary='''# Phase 2B executive summary

Phase 2B acquired and engineered usable data rather than running another model tournament. It completed an all-team NHL event slice, three NBA player seasons, NFL QB/line and injury archives, CFB advanced passing with aware schedules, and a full-season CBB team archive. **No accuracy improvement is claimed. No model, production behavior, scheduled workflow or frozen record changed.**

The information is substantially more detailed at event/player/participation level. These are newly acquired or enriched cohorts, not proven net-new matchups beyond every old archive and not new prospective evaluation outcomes. All historical families remain constrained research data; none receives unconditional historical point-in-time readiness A.

| Sport | Original families | New data / features | Newly validated historical games | Seasons / scope | PIT eligibility | Missingness | Live-data feasibility | Phase 2C readiness |
| --- | --- | --- | ---: | --- | --- | --- | --- | --- |
'''
    concise={'NHL':('Elo, goals, rates, rest','Shot geometry, manpower exposure, goalie histories','2024–25 early UTC prefix','2.71% initial history','Official event API works; no starter-announcement archive'),'NBA':('Team ratings and limited injury adjustment','Player minutes/usage histories; replacement-minute framework','2023/24/25 provider labels','5.61–6.06% prior minutes','Boxes, identity catalog and injury PDFs sampled; mappings/arrival gaps remain'),'NFL':('V4 team/QB features; 45 observed-feature research games','Prior QB/line participation plus 6,215 injury records','2024 regular season','EPA19.49%; OL11.76%; injury status54.48%','Public archives work; witnessed current report transitions still needed'),'CFB':('Team ratings and earlier QB counts','Team QB counts, aware schedule, retrospective EPA/CPOE','2024, 753regular+11playoff targets','4.91% initial history','Public archives work; CFBD needs credentials; no roster/opt-out history'),'CBB':('Team efficiency and existing roster challenger','Possession/efficiency histories; stricter venue validation','2024 provider season; 500 separate event samples','5.75% efficiency; strict sample venue100% unknown','Event API works; historical affiliation and player continuity missing')}
    for r in comparison:
        a,b,c,d,e=concise[r['sport']];summary+=f"| {r['sport']} | {a} | {b} | {r['validated_games']:,} | {c} | B constrained; original publication unknown | {d} | {e} | B development; C/D blockers remain |\n"
    summary+='''
NBA contains 96,689 player-game rows across 30 teams. CBB contains 12,480 team-game rows across 717 provider IDs, not 717 verified D1 teams. NHL contains 1,182 team rows plus 1,243 goalie observations; the 591-game prefix overlaps 38 games with the retained Seattle pilot, yielding 635 combined unique cached games—not 673. The old CFB date-only source and the new aware schedule are distinct datasets.

## Provider and data findings

- Successfully integrated official NHL events, SportsDataverse player/team/passing archives, nflverse statistics/snap counts/injury reports, ESPN identity/event samples, and official NBA injury documents. Raw payloads remain local; only compact evidence/code is committed.
- MoneyPuck asked for a license agreement; restricted NST/Reference/Torvik paths and 403s were respected. CFBD returned 401. NBA Stats/PBP Stats timed out in bounded samples. Independent hockeyR documentation is a useful xG lead, but separate data/model licensing and current model vintage remain unverified. No workaround, purchase or contact occurred.
- **Reliable NHL xG/GSAx and timestamped starter announcements were not acquired.** Event geometry is not xG. Prior goalie performance is available, with strict unknown/projected/confirmed receipt rules; actual postgame starters cannot stand in for earlier confirmations.
- NBA past player profiles are usable for constrained development. Actual target participants cannot define pregame rosters. Two injury PDFs do not establish publication times, player crosswalks or calibrated availability probabilities. Replacement redistribution is a testable hypothesis, not fitted impact.
- NFL support improved beyond the tiny receipt cohort: 272 historical games have QB/line participant features; injury data includes 201 QB and 1,119 T/G/C rows. Missing status means unknown. Injury GSIS IDs are not name-joined to PFR snap IDs; publication/transition and weather-forecast evidence remain missing.
- CFB has 2,951 passer-game rows, aggregated by canonical team because stable individual IDs are absent. Thirteen legitimate sack-only appearances were retained after review. Counts are available; EPA/CPOE model vintages are unverified. Official Indiana-home/UCLA-away evidence does not establish original feature ownership. Bowl predictions remain unsupported.
- CBB now has substantial unadjusted efficiency history. Strict historical venue classification and roster continuity did not become reliable: all 500 source-sample venue classes remain unknown without dated affiliation evidence. All 312 provider-neutral frozen records already had zero home advantage; that does not prove their venue labels or explain accuracy regression.

## Safeguards and decisions

The shared contract distinguishes event, effective, publication, observation, acquisition and revision clocks; default as-of rejects future or untrusted data. Raw hashing, immutable semantic history, separate receipts, incremental Parquet partitions and resumable bounded acquisition are implemented and tested. Publication is never inferred from retrieval, date labels or HTTP Last-Modified. Original source revision frequency remains unknown where only one snapshot exists.

477 main tests and 46 legacy research checks passed. Fresh preservation protects 325 model/evaluation entries, 25 ledger paths, all 195 Phase 2A artifacts and every original tracked file. Tests, source hashes, local data manifests and correction annotations are retained. No broad Phase 2C model fitting, new schedule, production change or merge was performed.

The strongest next development hypotheses are NHL geometry/manpower with a simple rating control; NBA known-roster player baselines; separate NFL QB/line/availability effects; CFB counts versus separately versioned calibration; and CBB efficiency with verified division/venue strata. Rights, source vintages, independent roster/announcement evidence and a new untouched evaluation protocol remain prerequisites for formal claims. No paid provider is necessary for the work completed here; additional xG/announcement rights may need owner approval or a commercial agreement, with pricing and suitability still unverified.

Review FEATURE_READINESS_MATRIX, POINT_IN_TIME_ARCHITECTURE, PROSPECTIVE_CAPTURE_PLAN and PHASE_2C_HANDOFF before approving further work. Phase 2C has not started. Progress is maintained in the implementation folder; the final review ZIP excludes raw large/restricted datasets and secrets.
'''
    (P/'EXECUTIVE_SUMMARY.md').write_text(summary)
    proposal={'enabled':False,'prediction_shadow_activation':False,'production_workflows_modified':False,'source_capture_only':True,'isolated_root':'/workspace/bp-phase2b-data/prospective/<source>/<version>','activation_requirements':['owner approves source rights/credentials/cadence','verified identity and time contract','documented provider limits and bounded disk/request budgets','manual replay passes duplicate/correction/failure tests'],'sources':[{'sport':'NBA','source':'official injury report index and newly referenced PDFs','proposed_interval_minutes':30,'allowed_endpoint_evidence':'evidence/nba/access_results.json','enabled':False,'blocked_on':'verified report-to-player mapping and allowed automation/rights'},{'sport':'NHL','source':'qualified projected/confirmed goalie announcements','source_url':None,'proposed_interval_minutes':15,'enabled':False,'blocked_on':'no qualified announcement provider or actual historical starter receipts'},{'sport':'NFL','source':'injury/line availability release capture','source_url':None,'proposed_interval_minutes':60,'enabled':False,'blocked_on':'qualified current report source and GSIS/PFR mapping; archive is not transition feed'},{'sport':'CFB','source':'QB/roster/opt-out announcements','source_url':None,'proposed_interval_minutes':60,'enabled':False,'blocked_on':'qualified timestamped source and ownership, no inferred starter labels'},{'sport':'CBB','source':'venue/roster changes','proposed_interval_minutes':1440,'enabled':False,'blocked_on':'authoritative dated affiliation and roster provider'},{'sport':'all','source':'completed-game advanced statistics','proposed_interval_minutes':1440,'enabled':False,'blocked_on':'per-provider policy, freshness and exact first-seen storage'}],'resource_plan':{'workers_per_provider':1,'max_requests_per_job_proposal':60,'unknown_published_rate_limits':'do not treat proposed cap as provider permission','raw_retention_days_proposal':30,'unchanged_state_events':0,'retry_after_handling':'defer to provider; never auth/robots bypass','heartbeat':'bounded local operational logs, no per-poll Git commit'},'licensing_or_paid_access':'No purchase made; explicit approval required for any new expense or restricted source use'}
    (C/'prospective_capture_requirements.json').write_text(json.dumps(proposal,indent=2)+'\n')
    print({'required_main_tests':main,'legacy_tests':legacy,'new_reports':'executive,quality,preservation,tests','capture_enabled':False})
if __name__=='__main__':run()
