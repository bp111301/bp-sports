# Reproduce Phase 2C

Branch `research/bp-sports-2-phase2c` inherits Phase 2B `61938685bc7c41e6964d2322de85dbae380551db`. Preparation protocol commit: `0fb667b0a`. Later exact source/publication commits are recorded in the implementation progress file and review PR.

Use isolated Python 3.12 and research/phase2c_20261217/requirements-research.txt. Runtime is CPU Linux x86_64, not Apple Silicon. Set OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1 and MKL_NUM_THREADS=1. All production dependencies remain unchanged. Plotting adds only isolated research matplotlib dependencies; full versions are in evidence/dependencies_v2.json.

Verify inherited inputs read-only with research.phase2b_20261216.validate_data.validate(); do not invoke its CLI to overwrite old evidence. Bulk cached source data remains under `/workspace/bp-phase2b-data`; new features/capture under `/workspace/bp-phase2c-data`. Raw provider bodies, shot tables, Parquet, databases and exploratory binary models are excluded from Git and the ZIP. Manifests declare exact absolute local paths and hashes. Missing local data or rights are a real reproduction blocker; do not fabricate inputs or re-download restricted sources.

Canonical research: NHL evidence/nhl/v4 with nhl_research.py and retained source/protocol versions; NBA results_v3.json / profiles_v3 / nba.py plus nba_replay.py; football/run_v2 with football/research.py and safeguards.py; CBB physical v2 with cbb.py and unchanged logical protocol v1. Run entry points from the research checkout only after reading the source's CLI/protocol and choosing NEW output versions. Existing immutable output directories refuse replacement. The saved JSON model/replay utilities can check probabilities without retraining. Do not recompute earlier feature estimates using future fitted weights.

Capture is manual only: `python -m research.phase2c_20261217.capture.poll --help`. Canonical normalized store is capture_v2; original capture_v1 is retained. Replaying cached observations requires no new network request. Approved single polls use reviewed permitted endpoints and new actual observation clocks; never backdate clocks or infer historical publication from HTTP metadata. Disabled configurations are outside workflows.

For regression, use `python -m research.phase2c_20261217.preservation prepare-regression --scratch NEW_PATH --output NEW_SETUP_JSON`; execute both exact returned commands in scratch. The helper restores the frozen bundle and unchanged legacy fixtures only there. Fresh six-branch preservation uses the explicit fetch in the preservation report, then `preservation closing --output NEW_JSON`.

Consolidation reads existing saved predictions and does not train; consolidate.py and plot_review.py require new output locations/clean reproduction copies because existing review outputs are immutable. Canonical qualification is candidate_qualification_v2.json; v1's overly broad NHL goalie lead is preserved with an annotation. Package with build_review_archive.py only when no archive exists. Internal CONTENTS_SHA256 and external catalog validate the compact review packet. Publication metadata and implementation progress are outside the prepublication archive snapshot.

No command in this research should merge production, activate schedules, promote a candidate or modify frozen/historical records. Any future activation is a separate reviewed action.
