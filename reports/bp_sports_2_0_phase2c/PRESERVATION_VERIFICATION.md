# Phase 2C preservation verification

**Closing verification passed** after a second fresh six-ref fetch at `2026-12-17T12:36:01.599673+00:00`. Evidence: `evidence/preservation/closing_v1.json`. All 325 protected entries, 25 ledger paths and 3,524 inherited files passed comparison against Phase 2A, Phase 2B and this phase’s baseline. No original file changed; legitimate production appends remained intact. The six closing SHAs matched the preparation table below. Final regression: 535 main and 46 legacy passes; logs and tested-source attestation are in evidence/tests.

The preparation baseline passed after a fresh fetch of all six production refs. At `2026-12-17T12:27:26.329592+00:00`, all **325 protected model/evaluation entries** and **25 ledger paths** passed comparison against both the Phase 2A and Phase 2B snapshots. Original receipt prefixes remain byte-preserved. Existing production workflows legitimately appended records; immutable original forecast fields were preserved under the inherited ledger rules. No production branch was checked out or edited.

| Branch | Pinned preparation SHA |
| --- | --- |
| main | `231e7bd51426aaa8527add71d9aae2906635715a` |
| nba-v1-research | `ab7ec23e144604e1ddba32a5e1bda12123eba6e4` |
| nba-v2-challenger | `22bb084db597a2936e865e922d6a36dcbe1bc6ce` |
| nhl-v1-research | `88f820aaa9a50cb435a4db5b2acd7fa49bcd2d00` |
| cbb-v1-research | `51de9ff844ab514c08f643ccbba27f36f74a85d8` |
| cbb-v2-challenger | `a37f2cf6d75456af522ad9a114a80aa2db5a8ffc` |

The isolated Phase 2C tree is based on Phase 2B head `61938685bc7c41e6964d2322de85dbae380551db`. All **3,524 inherited tracked files** are unchanged, including the **195 Phase 2A artifact/test entries** and **216 paths added in Phase 2B**. New research code, models, evidence and reports are written only to Phase 2C paths. This whole-tree comparison also protects inherited production configuration, dependencies, app code, workflow schedules and failed research artifacts.

Evidence: `evidence/preservation/baseline_v1.json`. The read-only helper is `research/phase2c_20261217/preservation.py`; it imports the inherited Phase 1 ledger-preservation rules rather than inventing a weaker new projection. It records all exact refs and refuses to overwrite evidence. A closing snapshot must be run after experiments, following another fresh fetch; preparation preservation is not represented as a closing verification.

## Closing procedure

Fetch these exact branches explicitly: `main`, `nba-v1-research`, `nba-v2-challenger`, `nhl-v1-research`, `cbb-v1-research`, and `cbb-v2-challenger`, into their corresponding `origin/` refs. Then run:

```sh
python -m research.phase2c_20261217.preservation closing
```

The closing result compares fresh production state to Phase 2A, Phase 2B, and the Phase 2C preparation baseline, permitting legitimate appends and allowed grading updates while protecting original immutable forecast fields. It also rechecks every inherited research-tree file against the exact Phase 2B parent. Choose a new `--output` path if retaining an additional closing snapshot. Never restore production data from a stale snapshot.

## Regression isolation

Once new experiment code has finished, prepare a new scratch directory:

```sh
python -m research.phase2c_20261217.preservation prepare-regression \
  --scratch /workspace/phase2c-regression-20261217-v1 \
  --output reports/bp_sports_2_0_phase2c/evidence/preservation/regression_setup_v1.json
```

This copies current code without `.git` or Python caches, decodes the existing NFL V4 base64 fragments only in scratch, and copies unchanged archived CFB/NHL confidence fixtures into scratch runtime paths. It hashes these copies and records Phase 2C Python source hashes. It does not refit, regenerate predictions, or run any test itself.

With the working directory set to scratch and numeric thread variables set to one, run `/tmp/bp-audit-venv/bin/python -m pytest -q tests/`. The inherited Phase 2B expectation is 477 passes before newly added Phase 2C tests. Run the eight explicit legacy confidence/projection/shadow modules recorded in the setup JSON; the inherited expectation is 46 passes. Do not use unrestricted repository-wide collection because old unrelated research modules have colliding module names. Test outcomes must be taken from the new logs, not these inherited expectations.
