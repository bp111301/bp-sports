# Reproduce acquisition and feature engineering

Branch research/bp-sports-2-phase2b is based on Phase 2Ahead 7 b 852356 ad 21043 e 5723 dc 4 c 62149 c 835 c 7 aa 8 fa, notamovingproductioncheckout. Parent Phase 2Aandfrozenartifacts remainunchanged. Exactprogress/resumeinstructions: ../bp_sports_2_0_implementation/PHASE_2B_PROGRESS.md.

Use isolated Python 3.12 with research/phase2b_20261216/requirements-research.txt; full baseline regressionalso needs inherited Phase 2Arequirements. No productiondependencychange. Rawcache/defaultexternaldatasets: /workspace/bp-phase2b-data; allcanonical paths/hashesin sportmanifests/consolidateddatasetmanifests. Do notcommit rawprovider payloads orlicensedbulk tables.

Source adapters under research/phase2b_20261216/{nhl,nba,football,cbb}; run acquisition scripts directly fromrepoworktree with documentedcachepaths. Cachehit/digestchecks avoidunchangeddownloads; interruptedsourcefetchresumes onlywithmatchingstrongvalidator or safelyrestarts. Sourcepolicy/robots/license/accessresults mustbereviewed before anyacquisition orbroaderuse.401/403/429 are actionableblocks, not invitations to disguise/bypass.

Every featurebuildrequires a new version/outputdirectory; retainedversionsmustnotbeoverwritten. CanonicalNBAfeatures_v4, NFLfeatures_v4, CFBadvanced_v2 and old calendarhistoryv 4, CBBfullseason_v2, NHL finalprefixcanonicalcoverage+validatedoutputs and separatelyretained SEApilotv 2/goaliev 3. Source/transform SHA-256 recordscapturecode version; correctedversionsandmetadataexplainwhyolderversionsaresuperseded. Re-downloadhashchanges create anew dataset version, notsilentreplacement.

Manual sharedcapture: `python -m research.phase2b_20261216.core.capture --payload <permitted-raw-file> --records <validated-record-json> --root <isolated-local-path> --source-id <id> --source-url <uri>`. It cannotbackdatefirst-observed/acquisition/hash, and nevercallsamodelor scheduler. Unknown IDsstayraw/unverified. Semanticstorepolicy mismatches requireexplicitnew version/migration; neverrekeyoldhistory silently.

Read-only datasetintegrity/coverage summaries are built by assemble_evidence.py after acquisitionfinalizes; existingconsolidatedversionpathsrefuseoverwrite. write_reports.py rendersnewcompactreports fromactualmanifests. Regressionuses isolatedscratch:decode NFL frozenbundle fragments thereonly, run `python -m pytest -q tests/`; legacy 46 checks requireunchangedarchivedconfidencefixturescopiedtoscratchruntimeasdocumented in Phase 2A. No regenerationofhistoricalevaluations.

Share ZIPis a reviewpacket(code/contracts/manifests/compactaggregateevidence), notabulkdatasnapshot or modelrelease. Raw data, restrictedcontent, credentials andunrelatedartifacts areexcluded. CONTENTS_SHA256and externalarchive validationverifyreadback. Localrawavailability/providerlicense/modelvintage and future PIT capturelimitations cannotbe solved by the ZIP.
