# Rollback and recovery

The storage track did not activate a collector, scheduled workflow, shadow candidate or production change. Its real remote mutation is limited to a new private research branch containing encrypted non-sensitive fixture checkpoints. The original private default branch and all production branches remain untouched. Keep those checkpoints as verification evidence; rollback does not require deleting their history.

For an authorized collector rollout, stop only that collector or schedule and preserve every acquired observation, raw payload, source receipt, incident, checkpoint and legitimate production append. Disable future writes without clearing its counters or first-seen history. An unhealthy or missing restored state must block acquisition rather than silently create a replacement archive.

To recover an encrypted snapshot:

1. Verify private repository/object access, exact branch/checkpoint reference, encryption key identity and approved capacity.
2. Download to a new isolated store, authenticate every encrypted object and validate the manifest/content hashes.
3. Restore into a **new** destination; verify every file, SQLite integrity and expected records.
4. Compare the recovered checkpoint with retained later receipts/events. Replay only through the reviewed deduplicating path, preserving original evidence clocks and identifying gaps explicitly.
5. Resume only after the fix, source rights, resource gates, monitoring and corresponding activation authorization are revalidated.

Never hard-reset main, force-push a data branch, restore an old complete tree over a newer ledger, erase unfavorable forecasts/grades, or delete legitimate records to reverse an implementation. A new receipt cannot recreate a lost historical first-seen timestamp. Keep both source histories if competing checkpoints require reconciliation.

Actual storage rollback-relevant verification includes two remote checkpoint restores from a fresh private clone, preservation of the original and incremental SQLite states, unchanged-state idempotence, wrong-key/tamper rejection, capacity failure without pointer advancement, WAL consistency and refusal to overwrite live paths. Hosted unattended restart, secret/key custody, runner access and cross-job recovery are not established by that manual pilot. Collection-specific activation and rollback results, if any, are documented by the rollout report rather than inferred from this storage test.
