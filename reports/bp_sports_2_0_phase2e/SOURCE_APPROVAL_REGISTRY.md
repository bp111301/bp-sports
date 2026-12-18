# Source approval registry

Phase 2E reviewed current publisher policies before activating collection. **Successful HTTP access, permissive robots rules and the repository owner's authorization do not supply provider rights.** The earlier Phase 2D samples remain preserved; this review does not retrospectively alter or relabel them.

The executable registry is `research/phase2e_20261217/policy/`. Its current reviewed scopes are in `evidence/policy/source_approval_registry_v2.json`; original version 1 and `policy_review_v1.json` remain preserved. Full policy bodies remain outside Git at `/workspace/bp-phase2e-data/policy`, with URL, actual retrieval time, response status and SHA-256 receipts. No source was contacted for permission, no purchase occurred, and no new negotiated, signed or click-through licensing agreement was accepted.

## Current decisions

| Source / collectors | Classification | Evidence and limits | Automation decision |
|---|---|---|---|
| Official NHL schedule and completed PBP | Requires licensing or owner decision | Current NHL terms restrict unauthorized scraping/automated compilation and limit general use to personal non-commercial information. No API-specific grant was verified. | New scripted acquisition disabled, including manually launched scripted batches. Cached Phase 2D data may support local replay without new source access. Provider authorization is needed; owner authorization alone cannot override restrictions. |
| ESPN NBA injuries; NFL provider injuries; CFB/CBB schedules, teams, statistics and venues | Not permitted under reviewed general terms without a source exception | Disney's terms expressly include ESPN and prohibit robot/spider/script extraction, data mining and compiling datasets. The public-search-index exception does not describe B.P. Sports. | Disabled. Do not substitute private storage, a research label, robots permission or HTTP 200 for express source authorization. |
| Official NFL injury/practice reports | Requires licensing or owner decision | NFL terms §1.3 prohibit systematic retrieval to compile a collection/database absent express prior written consent. No such consent is available. | Disabled for systematic scripted collection. Keep unknown game status unknown; existing fixtures/records remain unchanged. |
| Official NBA injury PDFs | Manual collection only | General terms allow certain single-computer personal downloads; they do not establish the project's automated parsing/retention rights. Statistical-database use also carries express-consent limits. Injury-document scope remains unresolved. | Human document review is distinct from the scripted collector. No new scripted PDF/index collection is approved. |
| NWS forecast source | Unverified; access blocked | Current disclaimer and API documentation requests returned 403; previous forecast access was also blocked. No alternate route or access-control bypass attempted. | Disabled. This does not assert that all government weather data is restricted; it records that this source's required verification/access gates did not pass. |
| nflverse raw sports tables, including upstream NFL/PFR/FTN content | Unverified for blanket activation | The **dataset-hosting** repository contains CC-BY 4.0 and invites programmatic downloads. That is better evidence than a code-only MIT license, but does not resolve every upstream/field-specific right. | No blanket raw-table activation. No player statistics, injury tables or PFR/FTN assets are added to the approved scope. |
| nflverse publishing/asset-availability metadata through GitHub REST | **Approved with restrictions** | Publisher README explicitly supports programmatic access; repository public license and official GitHub API conditional-request/rate-limit guidance were retrieved. The approved material is narrow publishing metadata, not sports-table content. | Technically eligible after independent private-storage, resource, operational and activation gates pass. This source approval does not itself activate a job. |

## Initial version 1 metadata scope

Only this endpoint is approved:

`GET https://api.github.com/repos/nflverse/nflverse-data/releases/tags/player_stats`

Use at most **two requests per day**, at least **43,200 seconds apart**, with conditional requests where supported and safe stops/backoff on 403/429/Retry-After. Published GitHub quotas remain additional limits; this is a stricter local scope, not a higher provider entitlement. No credentials may appear in URLs. Other hosts, release routes, query parameters, asset bodies, profiles or redirects are not implicitly approved.

The normalized retained values are release ID, tag, reported release publication/update fields, asset name/size/update/digest/count, and attribution. Names/paths must remain metadata rather than files to download. The pure normalizer rejects wrong release identities, duplicate asset names, invalid sizes/digests and malformed timestamps. Missing digests stay missing. Reported future timestamps receive a warning; original release publication is never treated as current asset arrival or current observation publication.

Exact endpoint response JSON may be retained **privately** for provenance and conditional-response caching. Incidental public author/profile fields in that raw response must not be normalized, indexed, published, followed or used for profiling. No profile or asset endpoint is fetched. Public raw API bodies are not authorized by this registry. Keep the attribution and license notice with derived metadata; no endorsement is implied. The published CC-BY permission does not impose a maximum term for licensed metadata, but the collector must declare a positive finite retention and satisfy storage/resource ceilings and private backup policy.

Attribution: `nflverse-data contributors; https://github.com/nflverse/nflverse-data; CC-BY-4.0; metadata-only, no endorsement`.

This is a narrowly scoped existing-public-permission assessment, not acceptance of a negotiated license and not a blanket rights determination for underlying professional sports data. A later expansion needs its own reviewed registry version.

## Enforcement and verification

`SourceApprovalRegistry.gate(config, mode='automated'|'bounded_manual')` defaults to deny. It checks reviewed status/evidence, exact HTTPS host/path/query scope, retained field whitelist, private-storage requirement, declared retention, interval and daily limits. `retain_raw_allowed` is explicit for the metadata response and false for unapproved feeds. The caller must independently verify actual private storage, quotas, restore, source schema/identity/clocks, monitoring and rollout state. Passing the source gate does not imply those other gates passed.

The initial ten focused deterministic tests passed. They cover denied live feeds in both scripted modes, HTTP/robots/owner flags not granting permission, endpoint traversal/credentials/lookalikes, unauthorized fields, storage/retention/rate limits, missing review evidence, duplicate registry entries, and safe metadata normalization. No data request to the eligible release endpoint was performed as part of this policy review; acquisition and actual observations must be reported by the controlled pilot/runner separately.

## Owner decisions

For original live sports feeds, obtain existing express provider authorization or a verifiable permitted API/data license covering automated acquisition, private retention, derived use and the planned source scope. A new purchase or binding agreement remains outside this assignment. Do not contact or accept terms on the owner's behalf automatically.

For the metadata-only alternative, resolve available private durable storage, backups/restore, account permissions, conservative resource limits and the actual activation path. It can track publisher availability/version changes; it is **not** a replacement for NHL event data, NFL injury reports, NBA confirmed availability or a model-performance improvement.

## Version 2 — distinct repository-metadata pilot

The authoritative executable default is now `source_approval_registry_v2.json`; version 1 and its exact source snapshots remain preserved. Primary live sports-feed decisions are unchanged. The original release metadata pilot, recorded in `evidence/manual_pilot/metadata_manual_v1.json`, received HTTP200 but **blocked the declared Content-Length before reading its body**, under the existing1MiB budget. It received zero body bytes and retained one reserved request, quota state, health incident and private restore evidence. This is an operational resource block, not a permission failure or a successful asset observation. Do not raise the byte cap or retry that release route before its12-hour interval.

A distinct, independently useful source is approved with restrictions:

`GET https://api.github.com/repos/nflverse/nflverse-data`

`source_id: nflverse_repository_metadata`

It observes only publisher repository availability/activity. It **cannot show whether any release, player-stat asset, injury report or sports dataset is fresh**. Retain only repo ID, exact full name, public visibility, default branch, reported pushed/update times, archived status, GitHub-reported license SPDX identifier and attribution. The SPDX value is metadata, not an automatic source-approval change or a license for upstream football data. The parser strips owner/profile fields and URLs, rejects nonpublic/wrong repository identities, and keeps publication time null.

Its own maximum is **one request per day, at least86,400seconds apart**. Both metadata sources now require `shared_request_budget_key: nflverse_metadata_pilot` with an aggregate ceiling of **two requests per day** in the **same persisted request ledger**. The prior failed request remains charged; changing source IDs or restoring state must not reset that reservation. The new source is a separate metadata stream, not an old-route retry or an attempt to obtain the same oversized asset listing through another route. The runner may supply `max_requests_day_global:2` or equivalent `shared_max_requests_day:2`; source-policy and coordinator enforcement must agree.

Private retention of the exact repository-metadata response is permitted for audit/cache under the same narrow conditions; incidental owner/profile material is not normalized, indexed, published or followed. No profile, asset, release or statistics URL is retrieved from this response. Source review uses the existing published permission and API guidance already captured; this policy amendment made **no new data request** and accepted no new agreement. Actual acquisition, size, observations, storage restore and any activation must be established by the controlled runner, not this registry.

Fourteen deterministic policy/parser tests now pass. Additional tests enforce the distinct endpoint and1/day cadence, shared unchanged2/day budget, field whitelist, public identity, unknown license values and the distinction between repository activity and asset freshness. The old10-test/source version remains preserved in `policy_v1_snapshot.py`, `metadata_v1_snapshot.py`, `verification_v1.json` and the original registry. Canonical new evidence is `metadata_recovery_review_v2.json` and `verification_v2.json`.
