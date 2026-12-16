# Preservation verification

Baseline main commit: `753ee335b2c59844e77514c47ced6feec1201140`.

`BASELINE_HASHES.json` captures SHA256 and byte count for all233 preexisting `model/`, `data/` and research evaluation-output files selected at setup (111,017,895 bytes). `verify_preservation.py` beside this report compares the working tree with those exact bytes. It reports zero changed/missing files. The production publishing checker also passes against the base, preserving original forecast cells while allowing only its documented settlement fields.

Run from repository root:

```
python reports/bp_sports_2_0_implementation/verify_preservation.py
python pipeline/verify_preservation.py --base 753ee335b2c59844e77514c47ced6feec1201140
```

New `data/reliability/result_corrections.jsonl` contains six source-verified observations with canonical IDs, old/new values, official URL, source digest, reason, verification time and correction IDs. None changes the winner. These records neither erase original observations nor add another counted result. Future registry/history paths are derivative, with reconstructed data explicitly labeled.

NHL commit `6f60eb600a5709c5cf6ef0f8afb8056ee52a6ffc` previously changed eleven historical files. `HISTORICAL_OUTPUT_VERSIONS.json` records both recoverable versions and their hashes. This implementation does not undo that prior historical event and makes no blanket claim that history was never overwritten. Companion PR #38 prevents that legacy branch workflow from repeating the write after approval.

Synthetic research runs publish distinct run directories and leave original evaluation hashes unchanged; duplicate run IDs and edits to published run files fail. No real model fit/backtest/refreeze/promotion ran. The NFL binary needed for tests was decoded from existing checked-in base64 fragments **only in `/tmp/bp-phase1-test`**, not written into the implementation checkout.

Scope: exact-byte checks cover the pinned implementation baseline. Read-only remote diagnostics use independently evolving research branches and do not assert those branches never change. Production data was not edited by this session.
