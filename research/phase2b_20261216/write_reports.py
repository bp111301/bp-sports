"""Final compact Phase2B reports from verified manifests, never model fitting."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[2];P=ROOT/'reports/bp_sports_2_0_phase2b';E=P/'evidence';C=E/'consolidated_v3'
def load(p):return json.loads(Path(p).read_text())
def write(name,body):(P/name).write_text(body.strip()+'\n')
def run():
    rows=load(C/'sport_comparison.json');providers=load(C/'provider_inventory.json');families=load(C/'feature_readiness.json');storage=load(C/'storage_measurement.json')
    heading='| Sport | Previously available | Newly acquired/engineered | Validated feature games | Seasons/scope | Historical PIT | Representative missingness | Live path | Phase2C readiness |\n| --- | --- | --- | ---: | --- | --- | --- | --- | --- |\n'
    for r in rows:
        rates='; '.join(f'{k}: {v:.2%}' if isinstance(v,(float,int)) else f'{k}: {v}' for k,v in r['missingness'].items() if k in ['near_net_share_5','shot_distance_5','prior3_counts','prior_efficiency','prior_minutes_by_season','qb_prior3_epa_per_dropback','ol_prior_two_game_retention'])
        heading+=f"| {r['sport']} | {r['original_families']} | {r['new_families']} | {r['validated_games']:,} | {r['seasons']} | {r['historical_point_in_time']} | {rates} | {r['live']} | {r['readiness']} |\n"
    write('DATA_COVERAGE_REPORT.md','''# Data coverage

'''+heading+'''
These are newly acquired or newly enriched feature cohorts, **not net-new matchup counts against every older archive**, nor new prospective predictions. Counts across sports, source samples and overlapping versions must not be added as independent observations. Feature/source coverage differs from model prediction coverage; no predictions were generated in Phase2B.

NHL canonical UTCprefix is separate from retained82SEA pilot; overlap and unique raw payload counts are recorded in NHL evidence. NBAseason labels refer to basketball seasons and type2provider scope;1231games in two seasons retains a cup/scope ambiguity, not a fabricated1230-game claim. CBB717provider team IDs are not717D1teams; historical division membership remains unverified. CFB has two distinct source clocks: oldmatchupline date-only exacttimestamp0%, new independently joined schedule awaretimestamps100%; publication remains0%both.

Full source/feature row counts, denominator/exclusions, season/team/month/provider-venue/game-type/cutoff coverage are under evidence/consolidated_v3/ and each sport folder. Where independent venue or cutoff labels are unavailable, unknown remains an explicit stratum. Do not infer source completeness from an absence of null numeric fields or an observed gap between sampled games.
''')
    reg=['# Data provider registry','','Each entry is a bounded provider/sport evaluation, not an endorsement or commercial license. All standard fields and original evidence paths are retained in evidence/consolidated_v3/provider_inventory.json/CSV. “Not established” means unverified; HTTP200 and code licenses alone do not authorize data redistribution.','','| Provider | Sports | Access/classification | Features / actual scope |','| --- | --- | --- | --- |']
    for r in providers:reg.append(f"| {r['provider_name']} | {r['sports']} | {r['classification']} | {r['available_features']} / {r['historical_date_coverage']} |")
    reg+=['','Official URLs, formats, requirements, free/paid status, licensing/redistribution, rate limits, update cadence, publication/revision behavior, identity mapping, reliability, complexity and live suitability are machine-readable. Source access probes and payload hashes identify what was actually inspected or downloaded. A provider’s advertised full archive is not counted as acquired coverage.']
    write('DATA_PROVIDER_REGISTRY.md','\n'.join(reg))
    write('SOURCE_ACCESS_AND_LICENSING.md','''# Source access and licensing

Successful bounded integrations: official NHL JSON event/roster/schedule APIs; nflverse player stats/snap counts/schedules; public SportsDataverse NBA player/CFB passing and schedule/CBB team-box archives; ESPN identity/scoreboard/incident samples; official NBA injury index and two PDFs. Raw payloads and derived bulk tables remain outside Git. Public access is technical evidence, not full legal clearance or proof of original historical availability.

MoneyPuck returned an explicit license notice rather than requested data; no xG payload or agreement was bypassed. Natural Stat Trick/Hockey Reference and Basketball Reference restricted relevant robots routes. BartTorvik restricted JSON/results/time-machine paths; SportsReference403stopped. CFBD401requires credentials/owner action; a key is not assumed to require payment. NBAStats/PBPStats samples timed out; that is a bounded access result, not a claim those providers are universally unavailable.

Independent hockeyR documentation/packageMIT and model training2011–2022were inspected. Current exported model vintage and separate model/data licenses were not established, so no weights/xGdata were acquired. Package/code license does not automatically license provider data. CBBGitHubrepositoryLICENSEmetadata reportedCC-BY4.0; inherited ESPN/source rights and historical vintages remain caveats. No restricted vendor mirror was used as a workaround.

Known crawl restrictions were respected, sources with401/403/429fail safely, and no credentials, paid API/subscription, cloud resource purchase, access-control circumvention, contact message or production integration was initiated. Numeric rate allowances remain unknown for several successful public endpoints; manual bounded serial acquisition is not permission for a commercial automated feed. NHLused roughlyone-second inter-request pacing and strict byte/status budgets.

Owner review is required before redistribution/commercial use where rights are unresolved, any credentialed/paid acquisition, or scheduled capture. Compact aggregate evidence/code/manifests in the review archive omit raw/restricted content. Source and licensing URLs/evidence hashes are in provider_inventory and source_access_results; read original terms before expanding use.
''')
    write('POINT_IN_TIME_ARCHITECTURE.md','''# Point-in-time research architecture

Four local layers: content-addressed raw payloads and immutable receipts; validated canonical rows and explicit identity/quality results; versioned Parquet/CSVfeature tables; separately frozen research dataset manifests and later experiments. No production schema migration or service was introduced. SQLite stores small semantic observation history; Parquet stores large feature partitions; JSON holds receipts/manifests. All bulk data is under /workspace/bp-phase2b-data outside Git.

Authoritative new contract: research/phase2b_20261216/core/contracts.py and contract_schema.json. It records sourceID/URL, canonical and provider IDs, feature/value, event/effective/publication/first-observed/acquisition/revision clocks, source version, quality, identity status, missingness reason, raw SHA256, transformation version, evidence class, eventID and data kind. Null timestamps are real unknowns. HTTP Last-Modified, filename/report-label, event/effective/acquisition clocks never become publication time automatically.

First observed can follow raw acquisition when normalization discovers a feature later. Formal knowledge-time eligibility considers the actual observation/acquisition/publication/revision clocks; effective state must also match the requested valid time. A date-only source keeps event_time=null rather than fabricated midnight. Actual futureweather/results cannot masquerade as earlier forecasts; known forecast issuance and future valid time are distinct.

Classes: verified_point_in_time is an actually witnessed source version, not proof of earlier history; conservatively_reconstructed is opt-in development data with explicit assumptions/atleast24h source-event embargo in the shared gate; research_retrospective remains descriptive only by default; unverified and invalid_quarantined stay blocked. As-of joins never substitute a future correction, choose arbitrarily between providers, or resolve contradictory same-clock values by hash ordering. Identity aliases have dated exact mappings, no fuzzy names/sign flips.

CaptureStore uses immutable SQLite rows and previous-value/event chains. First observation is preserved;100unchangedpolls leave database bytes unchanged. Poll/acquisition/report clock, URL and raw-payload-only changes do not create feature-state transitions; raw receipts retain source evidence separately. Stable source schema/model versions, quality/identity/effective state and actual feature changes are semantic. Raw IDs disambiguate unresolved canonical entities; missing raw identity stays at raw layer. Store semantic-policy versioning rejects unknown legacy policy rather than silently rekeying old events.

Fetcher provides declared-policy HTTPS, byte/time bounds, local cache, conditionalETag, strong-validator Range/If-Range resume, safe restart when ranges are ignored, corruption checks and401/403/429/redirect blocks. WeakETags cannot authorize byte concatenation. No authentication or robots bypass. IncrementalFeatures keys a partition by exact source hashes and transform hash, reuses unchanged validated outputs and never overwrites a published version.

Real integration evidence:52cached source facts acrossfive sports enter the contract with actual observation clocks; repeating input addszeroevents. None becomes eligible at historical formal cutoffs.42precisely timed rawfacts can be known after current capture;10oldCFBdate-only facts remain clock-blocked. This proves temporal/storage behavior, not player-roster availability, source freshness or model qualification. NewawareCFBsource remains a separate dataset. No model consumes this store automatically.
''')
    write('FEATURE_ENGINEERING_REPORT.md','''# Feature engineering

All new transformations are isolated under research/phase2b_20261216. No frozen weight, old forecast/evaluation, training routine or production feature source is changed.

NHL: actual attacking-net geometry from event ownership/defending-side; near-net and distance proxies are not xG or calibrated danger. Valid manpower excludes empty-net5v6asPP; unsupported contexts remain explicit. Prior games use declared source-time/UTCday cutoffs, target/future excluded, season reset and complete-prefix-only rest. Goalie profiles use independently supplied unknown/projected/confirmed scenarios and pre-cutoff announcement receipts; actual postgame goalie is not inferred as a pregame starter. Workload in incomplete histories is observed workload, not full workload/rest.

NBA: player-team-season past minutes/points/shot/turnover and usage proxies use actual aware UTCevent dates, train-free rolling5history and coldstart nulls. A per-game completed roster index is not pregame roster knowledge; independent roster at cutoff is required for query/aggregation. Prior reported-minute mean is not an empirically validated expected-minute/availability forecast, especially around missing/DNP records. Mechanical redistribution conserves a supplied minute budget but provides no fitted player quality or causal injury effect.

NFL: earlier team QB passing/rushing/count/EPA summaries, distinct GSIS/PFRnamespace ownership, prior observed OLparticipant-set retention. These are past contributors, not known futurestarting units or lineinjuries. EPAmodel vintage remains unverified; purecounts and model-derived values must be separated for formal use. The new 6,215-row injury archive has stable GSIS IDs but unknown original publication; provider date_modified is not a historical receipt, missing report status is not healthy, and PFR line IDs are not name-joined to GSIS injuries. Actual game weather/roof state is not archived pregame forecast evidence.

CFB: source/team/schedule/season/orientation checks; olddate-only calendar history and a separately acquired aware schedule join for advanced passing. Team QB aggregate avoids guessed player-name IDs. All2951passer rows are retained after recognizing13zero-attempt sack-only appearances as valid. Unknown source values stay unknown, invalid partial aggregates are flagged, and no future QB starter is inserted. EPA/CPOEprovider trainingvintage unverified; do not treat them as historically available calibrated signals.

CBB: paired team identity/score/awareclock/orientation guards before output; prior-day possessions estimate FGA-OREB+TOV+0.475FTA and unadjusted offensive/defensive efficiency. No denominator→null, notzero. This is not opponent-adjusted efficiency or historical roster continuity. Strict venue classification requires independent dated affiliation evidence; provider home/neutral labels alone are insufficient. All500strict sample venue classifications stayunknown. Frozen312provider-neutral rows alreadyhavezeroHCA; this doesnot validate flags or explain regression.

Generic helpers support exact dated identity, target-excluded rolling summaries, missingness, source corrections, partial schedule gaps, bounded coordinate/time-zone proxies and incremental write-once partitions. No actual travel itinerary, geographic advantage, objective motivation, forecast weather, projected lineup or player impact is manufactured from completed games.

Data-only distributions,3IQR flags and input-input correlations in consolidated_v3 are engineering development diagnostics. They do not test next-game outcomes, select a model, consume a new holdout or establish predictive value. No broad Phase2Cfit was run.
''')
    write('LEAKAGE_PREVENTION_REPORT.md','''# Leakage prevention

Default formal as-of accepts only data actually known by the requested cutoff, with verified identity and appropriate effective time. Future corrections cannot replace earlier source versions; current downloads cannot backdate first-seen history. Publication unknown staysnull. Retrospective estimates, including unverified xG/EPA/CPOEtraining vintages, cannot silently become PITevidence.

All source-derived rolling features exclude the target game and same/future declared day. Source-time precision is explicit: NBAactualUTCstart, NHLcanonicalprefixactualUTCstart, newCFBawarestarts, CBBawarestarts; oldCFBcalendar-only records remain blocked for precise cutoffs. Seasons/team transfers reset where declared. Incomplete schedules provide observed gaps/lower-information histories, not invented exactrest. Missing values/denominators are explicit; legitimate zero events are not dropped as corrupt.

Correctness discoveries were fixed in new local versions: NBAdate-only future-minute issue; NHLwrong-net/empty-net/sparse-rest issues; CFBdate-only precision and valid sack-only rows; CBBknown pair conflicts before publication. Previous local outputs and all Phase2Aoutputs were preserved. The NHLintermediate CSVpath overwrite/restoration is transparently annotated with exact matching original hashes; no Phase2Aorproduction record was affected.

Goalie and player queries require independently known target identity/roster/announcement states. Actual future starters/minutes cannot define an earlier lineup. Unknown/projected/confirmed scenarios remain distinct. RawPDFclocklabels and HTTPheaders do not prove publication; two downloaded reports are not a validated historical availability-transition cohort. Actual weather is not a forecast.

Small deterministic tests mutate future/current outcomes, event clocks, identities, denominators, source versions, duplicate observations and partial failures. Rawhashes, immutable/versioned stores, same-clock conflict checks,100no-op polls and resumable download validators prevent silent corruption/churn. All baseline regressions and historical preservation checks are required before final handoff.
''')
    ready=['# Feature readiness matrix','','A=readyforformalresearch;B=limitedresearchwithexplicitconstraints;C=futurecapture/evidenceneeded;D=ownerapproval/credential/licensing/paidaccess;E=rejected/unreliable/leakagerisk. Downloadabilityaloneisnoreadinessproof. **No new feature family receives unconditional historical PIT/Aqualification.**','','| Sport | Family | Grade | Required constraints |','| --- | --- | --- | --- |']
    for f in families:ready.append(f"| {f['sport']} | {f['family']} | {f['grade']} | {f['constraints']} |")
    ready+=['','EPA/CPOEunknown-training-vintage and third-partyxG remain retrospective diagnostics, not approved historically PITinputs. CFBfrozenV1postseason scope staysunchanged. Unknownvenue/roster/confirmedstarter sources cannot be cleared by a new field name. Bfeatures can motivate separately approved development studies; formal validation requires a properly reserved cohort and verified source-time contract.']
    write('FEATURE_READINESS_MATRIX.md','\n'.join(ready))
    write('FEATURE_INVENTORY.md','''# Feature inventory

Canonical family inventory, source IDs/URLs, available vsblocked scope, exact source/transform hashes, missingness, time classes and live/research constraints are in evidence/consolidated_v3/feature_readiness.json/CSV, sport_comparison, dataset_manifests and feature_missingness_distributions. Fine-grained definitions/source manifests remain under each sport directory and source adapters.

Actualnewfamilies: NHLprior geometry/manpower and rawgoalieprofiles; NBApriorplayer minutes/usage and testable replacement-minute algebra; NFLpriorQBcounts/EPA and OLparticipant continuity; CFBawareteamQBpassing/counts plus constrained model-derived diagnostics; CBBprior possessions/unadjusted efficiency and stricter venue consistency. None is shown to improve model accuracy here.

Blocked/proposed: NHLxG/GSAx and timestamped goalie announcements; NBAlineups/injury-to-ID transitions/expected minutes/playerimpact; NFLlineinjuries/starter confirmations/forecastweather; CFBupcomingQBownership/opt-outs/rosters/bowlmodel; CBBverified historicalarena affiliations/returning production/transfer/lineup continuity and complete opponent adjustment. Do not turn missingness into arbitrary0or infer a new actualstarter from a completed box.

Numerical missingness applies to declared source/feature cohort only. Source coverage, canonical ID scope, provider-type scope, game-type/classification, date precision and publication completeness are separate dimensions. Zero duplicate/IDconflicts within the accepted payloads is not proof that all historical teams/schedules are covered. Rawsource distribution/licensing and source model-vintage caveats apply to every dependent family.
''')
    write('PROSPECTIVE_CAPTURE_PLAN.md','''# Proposed research-only prospective capture

**All proposed schedules are disabled.** No .github/workflow, Streamlitpath or model/prediction behavior changes. Manual local acquisition was authorized and performed; scheduled capture, provider licensing/credentials and any challenger activation require separate approval. Capture data is distinct from prediction shadow activation.

Use core/capture.py or an approved provider adapter to retain immutable rawpayload+receipt and semantic observations under an isolated local data root. Record canonical/provider/event IDs, rawhash, sourceURI/version, quality, actualfirstseen/acquisition, independentpublication ifknown and previous/newvalue/event IDs. No message/email delivery or new notification flow is enabled.

Proposal cadence (subject to verified provider limits/rights): officialNBAreport index every30minutes during declared game-day windows, fetch only newly referenced permittedPDFs; approved goalie announcement source every10–15minutes in2–3hour pregame window; NFLofficialavailability at coarse30–60minutes plus documented report releases; CFB/CBBroster/venue updates daily then limitedgame-daypoll ifa qualifiedsourceexists; advancedcompleted-game statistics daily and afterfinals with boundedbackoff. Unsupported sources have no fake URL or enabled schedule. Alloneworker/provider, currentendpoint policies, Retry-After and byte/diskbudgets precede any activation.

Unchanged state creates no featureevent, even reportURL/header/clock changes; rawreceipt/heartbeat remains local metadata. Source/schema/model or actualvalue/identity/quality changes create append-only versioned observations. Heartbeat logs are bounded/rotated outsideGit; no per-poll timestamp commits. SQLitepolicy guards reject silent history rekeying. Retain rawreport before parsing so ambiguous players can remain unverified until exactcanonical mapping; do not guess names.

NHLunknown/projected/confirmed goalies require sourceassertion and appropriately timestamped evidence; postgameactualstarter forbidden. NBAavailability categories are preserved without fixed probabilities. Early/late datasets require snapshots actually witnessed before their cutoffs and known rosters. NFLline/QB and CFBstarter/opt-out reports require independently resolvedownership. CBBvenue revisions need authoritative historical affiliation, not current arena alone.

Before activation: owner approves exact source/rights/window/cost, validate identities/time/schema, replay duplicate/correction/failure cases, set conservative request caps, diskretention and stale-input alerts, and keep currentproductionpolling untouched. Suggested initial retention30daysforlicensedrawsnapshots plus permanentcompactmanifest/transitionhistory is a proposal, not a configured deletion job. Neverdelete legitimate forecast/grade/research records.
''')
    write('STORAGE_AND_RESOURCE_REPORT.md',f'''# Storage and resources

Measured research cache: {storage['measured_cache_bytes']:,}bytes across{storage['files']:,}files at`/workspace/bp-phase2b-data`, including retained versions and some named/content-addressed copies. Selected canonical featurepayloads total{storage['feature_payload_bytes']:,}bytes; this is not unique networkdownloadsize. No rawlarge payloads or featurebulk tables are committed to Git. All sources have hashes and local manifests; localcache is not a hosted backup guarantee.

Raw: content-addressed bytes and immutableJSONreceipts. Validated/features: season/entity partitioned Parquet or bounded CSV with write-once versionpaths. SQLite: local semanticmetadata/observation chains. Research: manifests pin source/transform/output hashes and acceptance policy. IncrementalFeatures reuses unchanged validated source/transform partitions; RawFetcher resumes only against stable byte validators. Cachepointers/partialfiles are operational metadata, never historical predictions.

Compute: existing Linux3CPUresearch environment,1numericthread/process, noGPU/model tournament. Cachedfeature builds are bounded tabular transforms; no paid API, subscription, storage service or cloud allocation purchased. Exact packageversions in research/phase2b_20261216/requirements-research.txt, with inheritedPhase2Adependencies for regression only. Production requirements stay unchanged.

Planning only: NHLpublicPBP averaged roughly0.1–0.2MB/game in tested source, so a full~1312game season could be~0.13–0.26GB beforeduplicatecachecopies. At one request/second plusobservedHTTP latency, fullseasontakes tensofminutes; verifyproviderlimits/rights before expansion. NBAplayer archives tested roughly0.7MB/season; expanded raw/statcache sizes vary withschema. Capturestorage depends on actualchangedpayloads, notnumberofsemanticchanges; measurepilotbeforecommitting a permanentretentionbudget. No forecast data is removed to save space.
''')
    write('REMAINING_LIMITATIONS.md','''# Remaining limitations

- No acquired historicalsource proved originalpublication clocks. Newcurrentreceipts establish currentobservation only. Allhistoricalderivedfamilies are constrainedB/retrospective, not unconditionalA or newuntouched evaluation data.
- NHLxG/GSAx and empirical timestampedstarter announcements not acquired; MoneyPucklicensing and hockeyRdata/model rights/currentvintage unresolved. Eventgeometry is not expectedgoals. Boundedprefix is not completefullseason/leaguehistory outsideits dates.
- NBAactual-roster-indexed tables cannot supply earlier rosteravailability. DNP/missingminutes differ; reportedminute means are notavailability-weightedexpectedminutes. Replacement algebra hasnoempiricalimpactcoefficients/calibratedstatus probabilities. Type2cup/scope ambiguity retained.
- NFL EPA model vintage, verified pregame lineup/line availability and historical weather forecast issuance remain missing. A new 6,215-row injury archive is available for limited retrospective status research; 54.48% report statuses are unknown, not healthy. PriorOLparticipants are notfuturestartinglinecontinuity orimpact. Actualweather/roof fields excluded asforecastsubstitutes.
- CFBindividualpasserIDs absent, so onlyteamaggregates. EPA/CPOEtrainingvintage unknown. Newaware schedule solves eventclockprecision only; oldcalendar-onlysource stilldate-only. Indiana/UCLAfeatureownership unproven; authoritativeorderedIDs alone cannotclearquarantine. Bowlopt-out/rosterhistory stillinsufficient.
- CBB717providerIDs notverifiedhistoricalD1membership. Strict500samplevenueclasses unknown, currentarenas nothistoricalproof; fullteamarchive lackslongitudinalroster/lineup evidence. Estimatedpossessions are notopponent-adjustedefficiency. NeutralHCAzero testdoesnot explainregression.
- PublicAPIaccess/code license doesnotgrantallcommercial/dataredistributionrights; severalproviderrestrictions respected. No paidaccess assumed; futuresourceapprovalneeded whereindicated.
- Sourcehash/time receipts do not measure historicalrevisionfrequency withoneobservation. Sparse/firstseason/newentity history and unknownvenue/gametype/cutoffstrata remainexplicit. Outlierdescriptors flagvalues withoutremovinghardgames orasserting errors.
- No models trained, noaccuracytest/gainclaim, nofinalholdoutopened forselection, noPhase2Cstarted. ExistingPhase2Aunqualifiedresults andfrozenproductionrecords preserved. Newqualifieddata alone cannotpromise higherhit rates.
- Rawlocalcache must be retained/backedup underapprovedrights; Git/shareZIPcontains onlycode/compactevidence, not self-containedlarge data. Re-downloads mayyieldproviderrevisions and require newdatasetversion.
- Phase1residual403owner/securitypermissions, hosted/runtime differences, watchdogoverlap/concurrentwriters/forecastgaps andunverifiedlong-termnotifications remain; nounrelatedinfrastructureredesign performed.
''')
    write('PHASE_2C_HANDOFF.md','''# Phase 2C handoff — not started

Phase2Bcompleted permitted acquisition/engineering and quality gates. **NoPhase2Cmodeltournament, promotion, scheduledcapture or productionmerge is authorized orperformed.** Allnewhistoricalfamilies remainlimitedB/C/D/E asdocumented.

Priority1: compare a frozen simpleNHLteamrating/logistic control with newstrictprefixgeometry/manpower features on declareddevelopment data, once rights/vintage/cohortpolicyareapproved. Reservefuture untouchedprospective evidence; do not retuneold2025–26diagnostic. Do notinsertunlicensedxG; separateunknown/projected/confirmed goalie scenarios onlywithrealpre-cutoffreceipts.

Priority2: NBAplayerhistory with independentlyknownrosters; distinguish DNPfrommissing, calibrateavailability fromnewtimedtransitions, estimate residualavailabilityrelative toalreadyinjury-affectedteamratings toavoiddouble-counting. Replacementimpact is ahypothesis, not existing validatedweights.

Priority3: NFLQBcount/OLparticipantcontinuity ablations on a muchlarger reconstructedhistoricalcohort than45receipts, with frozenV4retained. Separatepurecounts fromunverifiedEPAmodelvintage, QBquality fromavailability, andpastlineparticipation fromfuturelineinjury. Do notsubstituteactualweatherforecasts.

Priority4: CFBteam-QBcounts and separatelydatedcalibration controls, with properawarecutoffs andverifiedfeatureownership. KeepCPOE/EPAformaleligibility blocked untilmodelvintage clear; no individualstarter/nameguess. Bowlmodelstaysunsupported.

Priority5: CBBcomplete-source unadjustedefficiency then verifiedD1/neutral/roster strata. Currentfrozenneutralhomeadvantagealreadyzero; investigatealternativehypotheses withoutassumingthatfield causedlosses. Newvenue/rosterfeatures requireauthoritativehistory, notcurrentlabels.

Before anyPhase2C: approve scope, datasettimeclasses/licensing and fixedhypotheses/splits, retainallsuccesses/failures, set untouchedfutureholdout/pairedcoverageprotocol andcompatibleisolatedruntime. ReadinessBdoesnotwaivePITconstraints. Prospectivecaptureissource-dataobservation, separatefromchallengerpredictionactivation, and bothrequireappropriateapproval. No modelcanreplaceproductionwithout explicitownerdecision.
''')
    write('REPRODUCE.md','''# Reproduce acquisition and feature engineering

Branch research/bp-sports-2-phase2b is based onPhase2Ahead7b852356ad21043e5723dc4c62149c835c7aa8fa, notamovingproductioncheckout. ParentPhase2Aandfrozenartifacts remainunchanged. Exactprogress/resumeinstructions: ../bp_sports_2_0_implementation/PHASE_2B_PROGRESS.md.

Use isolatedPython3.12with research/phase2b_20261216/requirements-research.txt; fullbaseline regressionalso needs inheritedPhase2Arequirements. No productiondependencychange. Rawcache/defaultexternaldatasets: /workspace/bp-phase2b-data; allcanonical paths/hashesin sportmanifests/consolidateddatasetmanifests. Do notcommit rawprovider payloads orlicensedbulk tables.

Source adapters under research/phase2b_20261216/{nhl,nba,football,cbb}; run acquisition scriptsdirectly fromrepoworktree with documentedcachepaths. Cachehit/digestchecks avoidunchangeddownloads; interruptedsourcefetchresumes onlywithmatchingstrongvalidator or safelyrestarts. Sourcepolicy/robots/license/accessresults mustbereviewed beforeanyacquisition orbroaderuse.401/403/429are actionableblocks, not invitations to disguise/bypass.

Every featurebuildrequires a newversion/outputdirectory; retainedversionsmustnotbeoverwritten. CanonicalNBAfeatures_v4, NFLfeatures_v4, CFBadvanced_v2 and oldcalendarhistoryv4, CBBfullseason_v2, NHLfinalprefixcanonicalcoverage+validatedoutputs and separatelyretainedSEApilotv2/goaliev3. Source/transformSHA256recordscapturecodeversion; correctedversionsandmetadataexplainwhyolderversionsaresuperseded. Re-downloadhashchanges create anewdatasetversion, notsilentreplacement.

Manual sharedcapture: `python -m research.phase2b_20261216.core.capture --payload <permitted-raw-file> --records <validated-record-json> --root <isolated-local-path> --source-id <id> --source-url <uri>`. It cannotbackdatefirst-observed/acquisition/hash, and nevercallsamodelor scheduler. UnknownIDsstayraw/unverified. Semanticstorepolicy mismatches requireexplicitnewversion/migration; neverrekeyoldhistory silently.

Read-only datasetintegrity/coverage summaries are built by assemble_evidence.py after acquisitionfinalizes; existingconsolidatedversionpathsrefuseoverwrite. write_reports.py rendersnewcompactreports fromactualmanifests. Regressionuses isolatedscratch:decodeNFLfrozenbundle fragments thereonly, run `python -m pytest -q tests/`; legacy46checks requireunchangedarchivedconfidencefixturescopiedtoscratchruntimeasdocumented inPhase2A. No regenerationofhistoricalevaluations.

ShareZIPis a reviewpacket(code/contracts/manifests/compactaggregateevidence), notabulkdatasnapshot or modelrelease. Rawdata, restrictedcontent, credentials andunrelatedartifacts areexcluded. CONTENTS_SHA256and externalarchivevalidationverifyreadback. Localrawavailability/providerlicense/modelvintage and futurePITcapturelimitations cannotbe solved by theZIP.
''')
    return rows
if __name__=='__main__':
    rows=run();print('Rendered methods/provider/coverage/readiness/handoff reports for',len(rows),'sports')
