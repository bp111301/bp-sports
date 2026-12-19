# Health evidence versions

Canonical implementation: health.py, schema phase2e-collection-health-v2. Canonical fixture and actual archive readback: *_v4.json / *_v4.md. final_validation_v1.json pins final source/tests.

Earlier v1/v2/v3 evidence remains intact. Pre-release corrections bound fixture/operational/archive modes, represented missing resource metrics as null, and preserved append order when clocks tie. Source snapshots health_v1_snapshot.py, health_v2_snapshot.py and health_v3_snapshot.py match earlier implementation stages. No current source was polled and no collector/notification schedule was installed by these smokes.
