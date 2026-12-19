# Private storage implementation

An existing owner-controlled **private GitHub repository** was available with push/admin permissions. It initially contained only a 14-byte README and reported zero KiB; no new repository or paid service was created. The production B.P. Sports repository is public and was not used for stored source bodies. AWS storage was unavailable through the configured workspace: `/workspace/.aws` is empty, relevant credential/profile environment variables are absent, and the AWS CLI is not installed. No platform instance-metadata credential probing occurred.

## Actual private backup and restore

The storage track completed a real, bounded remote pilot on a **new dedicated research branch** of the existing private repository. Two meaningful synthetic fixture revisions produced encrypted JSON/SQLite checkpoints. A fresh HTTPS clone independently retrieved the data; both original and incremental states restored into new local directories, with hashes and SQLite integrity/row counts verified. The private default branch and original README remained unchanged. The final transported snapshot tree was **17,831 bytes**, below the approved 1 MiB pilot ceiling.

The pilot retained both immutable checkpoint versions. Repeating an unchanged snapshot created zero new encrypted objects. A second test of the reusable private transport API verified remote readback/restore again and created no new Git commit for unchanged content. This is actual remote private storage verification with non-sensitive fixtures, not a synthetic network mock or an unattended collection claim.

Canonical evidence:

- `evidence/storage/private_remote_restore_v1.json`
- `evidence/storage/reusable_private_api_v2.json` (v1 retained with its original source snapshot)
- `evidence/storage/infrastructure_inventory_v1.json`

Exact private repository coordinates and the local key path are kept only in `/workspace/bp-phase2e-data/storage/private-remote-pilot-v1/private-infrastructure-detail.json`, owner-readable locally. The public review evidence uses an alias/hash, branch reference and exact private commit/checkpoint hashes. No key or credential value is in the repository or ZIP.

## Implementation and safeguards

`storage.py` provides `EncryptedSnapshotStore`:

- AES-256-GCM objects with random nonces, authenticated schema/content identifiers and plaintext SHA-256 content addressing.
- Immutable encrypted object/checkpoint history; unchanged data deduplicates instead of regenerating ciphertext.
- Separate owner-only local key, never included in a snapshot or remote transport; 0700 directories and 0600 files.
- SQLite's consistent backup API, including WAL-backed databases; per-archive/process locks around snapshot capture.
- Explicit file/store growth caps, checkpoint compare-and-swap and atomic pointer publication.
- Safe new-path restoration with content authentication, SHA/length verification, SQLite integrity checking and no overwrite of live history.
- Rejection of symlinks, credential/key files, unsafe restore paths, unknown/lost source state and unsupported capacity.

`storage_git.py` transports only declared synthetic fixtures or approved non-sensitive metadata to an existing private repository, with a dedicated research branch and bounded namespace. It rechecks privacy/push access, rejects non-fast-forward or stale checkpoint history, preserves all prior immutable objects and never force-pushes or modifies the default branch. No workflow, secret or Git LFS resource is created. The default transport limit is 1 MiB for the controlled pilot; it is not a large-retention authorization.

A `semantic_change=False` call performs no network operation or Git commit. It explicitly reports that local unchanged-poll receipts are deferred, rather than claiming they were durably checkpointed. Any future retention design must distinguish meaningful observations/receipts from repeated unchanged polling and define the acceptable retention/recovery contract before unattended operation.

## What is and is not operational

**Private remote backup and actual restore work for a bounded manual non-sensitive pilot.** This does not yet establish unattended collector storage. The generic encrypted-archive activation gate remains false because a runner's access/restore and durable encryption-key custody have not been independently verified. The present random key is local, so losing that workspace/key would make the encrypted fixture unreadable despite the remote ciphertext surviving.

For publisher-owned non-sensitive release metadata, a separately reviewed native workflow in the private repository can avoid cross-repository credentials and may not require client-side encryption-key custody. Its own `GITHUB_TOKEN` access and actual runner restore still need verification. Cross-repository secrets are therefore not inherently necessary. The storage track did not create or dispatch a workflow.

Account Actions billing, private Actions settings/default workflow permissions, and the production repository's secret-name listing returned **403: resource not accessible by integration**. This is a permissions limitation, not proof that Actions, secrets or free quota are absent. Inherited workflow files reference the built-in `github.token`, with no named-secret references found; that search is not a complete secret inventory. No connector OAuth token was extracted, copied into a secret or transferred to another environment.

## Limits, costs and retention

The private Git fixture is deliberately tiny and uses existing regular Git storage, with no new repository, subscription, cloud bucket, paid API or Git LFS. Its success does not prove account-wide quotas, billing headroom, indefinite retention, or suitability for the Phase 2D estimate of 0.24–2.37 GB/month. Git history retains old objects; large/raw collector archives need a separately approved capacity/retention strategy and hard ceilings. No automatic deletion or expiry of preserved observations is implemented.

Fourteen focused tests passed. They cover encryption/restore, WAL consistency, unchanged-object deduplication, incremental checkpoints, wrong keys, tampering, permissions, path/symlink/credential guards, caps, stale checkpoints the distinction between local/manual restore and unattended readiness, and bounded transport subprocess timeouts. Root release regression results are recorded separately in TEST_RESULTS.

Private Git/CLI operations have a configurable 1–30 second subprocess timeout (default30). A whole-run deadline remains the coordinator’s responsibility. An unpublished local commit blocks reuse of that transport worktree; use a fresh verified readback rather than a reset or force push. Source snapshot `storage_git_v1_pre_timeouts.py` retains the exact implementation used by the first remote API verification. Current timeout-hardened API readback/restore passed without a new remote commit.

The automated gate additionally requires `runtime_state_restored=True` for the current run’s control/archive state. A past fixture restore cannot satisfy that condition. It defaults false; ephemeral workers must restore verified state instead of resetting first-seen history or resource counters. Canonical storage verification is `evidence/storage/final_validation_v4.json`; prior source and verification versions remain retained.

Publication now stages an exact encrypted tree under the same lock used by snapshot writers, then releases the archive lock before network operations. A bounded worktree lock serializes Git index/commit/push operations. Tests confirm that later local checkpoint advancement does not change a staged upload, and that crash-left plaintext/temporary files cannot enter the encrypted transport. Earlier transport source versions and remote proof remain preserved; the root approved-metadata pilot provides current end-to-end integration evidence.
