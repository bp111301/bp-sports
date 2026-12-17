# Disabled collection configuration

These files are review documents outside `.github/workflows`. They contain no GitHub `on` trigger, runnable job, cron entry, background daemon or workflow-dispatch action. Committing them cannot activate collection. The JSON schedule is an event-aware budget proposal, not a verified source list or activation authorization.

No automated writer to Git is supplied. A future approved implementation must use trusted pinned code, least privilege, a single serialized restore/capture/persist group, per-store locks, private durable state, and immutable backup/version manifests. Local filesystem locks do not coordinate different machines; GitHub concurrency must serialize the complete state round trip. GitHub artifacts expire and cannot be the only permanent observation archive. Never place restricted raw data in a public repository or public artifact.

Source rights, durable backend, retention, source mappings/freshness, operational notifications and explicit data-collection approval remain unresolved prerequisites. NHL shadow activation and future promotion are separate approvals. No request is sent by reading these files.
