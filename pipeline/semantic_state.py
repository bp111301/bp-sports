"""Persist durable changes, retaining timestamps of the last meaningful transition.

Polling timestamps belong in runner logs, not the versioned state. Never use this
projection for immutable forecast receipts: capture timestamps are evidence.
"""
import json
import os
import tempfile
from pathlib import Path

POLL_FIELDS = frozenset({'updated_at_utc', 'results_checked_at_utc', 'checked_at_utc',
                         'attempted_at_utc', 'last_success_at_utc'})


def semantic(value, ignored_fields=POLL_FIELDS):
    if isinstance(value, dict):
        return {k: semantic(v, ignored_fields) for k, v in value.items() if k not in ignored_fields}
    if isinstance(value, list):
        return [semantic(v, ignored_fields) for v in value]
    return value


def write_json_if_changed(path, value, ignored_fields=POLL_FIELDS):
    """Return False without touching bytes/mtime for an unchanged durable state."""
    path = Path(path)
    if path.exists():
        previous = json.loads(path.read_text())
        if semantic(previous, ignored_fields) == semantic(value, ignored_fields):
            return False
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(value, indent=2, allow_nan=False) + '\n'
    # Unique temporary files avoid parallel writers corrupting a partial file;
    # workflow concurrency still serializes branch updates.
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=path.name + '.', suffix='.partial')
    try:
        with os.fdopen(fd, 'w') as stream:
            stream.write(encoded)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)
    return True
