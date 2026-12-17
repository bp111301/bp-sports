"""Isolated prospective archive wrapping the inherited point-in-time contract.

A process lock covers schema initialization, normalization and semantic persistence.
Every poll has an atomic write-once receipt; unchanged values do not add semantic
observations or Git commits. No networking, scheduler or prediction model is called.
"""
from __future__ import annotations
from contextlib import contextmanager
from dataclasses import fields
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import fcntl
import hashlib
import json
import os
import tempfile
import time
from research.phase2b_20261216.core.contracts import Observation, as_of_join, canonical, utc
from research.phase2b_20261216.core.storage import CaptureStore, RawStore

DEFAULT_APPROVED_ROOT = Path('/workspace/bp-phase2d-data')
REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
VERSION = 'phase2d-observation-archive-v1'


def sha256(data):
    return hashlib.sha256(data).hexdigest()


class ObservationArchive:
    def __init__(self, root, *, approved_root=DEFAULT_APPROVED_ROOT, lock_timeout=30):
        self.root = Path(root).resolve()
        approved = Path(approved_root).resolve()
        if self.root == approved or approved not in self.root.parents:
            raise ValueError('archive must be a dedicated child of the approved isolated root')
        if self.root == REPOSITORY_ROOT or REPOSITORY_ROOT in self.root.parents:
            raise ValueError('research observations cannot be stored in repository/public paths')
        # The managed machine may version /workspace or /tmp itself. The
        # explicitly approved cache namespace is intentional; reject nested
        # project checkouts inside that namespace, not the machine's root.
        scoped = [p for p in [self.root, *self.root.parents] if p == approved or approved in p.parents]
        if any((parent / '.git').exists() for parent in scoped):
            raise ValueError('archive cannot reside in a nested Git checkout')
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.lock_timeout = lock_timeout
        if not 0 < lock_timeout <= 30:
            raise ValueError('bounded lock timeout required')
        with self._locked():
            CaptureStore(self.root / 'observations.sqlite')
            (self.root / 'poll_receipts').mkdir(exist_ok=True)

    @contextmanager
    def _locked(self):
        with (self.root / '.archive.lock').open('a+b') as lock:
            start = time.monotonic()
            while True:
                try:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if time.monotonic() - start >= self.lock_timeout:
                        raise TimeoutError('observation archive busy; safe retry later')
                    time.sleep(.02)
            try:
                yield
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    def _receipt(self, body):
        payload = (canonical(body) + '\n').encode()
        digest = sha256(payload)
        target = self.root / 'poll_receipts' / (digest + '.json')
        with tempfile.NamedTemporaryFile(dir=target.parent, prefix='.incoming-', delete=False) as f:
            temporary = Path(f.name)
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        try:
            try:
                os.link(temporary, target)
            except FileExistsError:
                if target.read_bytes() != payload:
                    raise ValueError('receipt hash collision or corruption')
        finally:
            temporary.unlink(missing_ok=True)
        return {'path': str(target), 'sha256': digest, 'bytes': len(payload)}

    def record_poll(self, payload, records, *, source_id, source_url, http_status=200,
                    etag=None, http_last_modified=None, retry_after=None,
                    source_schema_version='unknown', failure_reason=None):
        """Persist a real local receipt now; caller-supplied observation clocks forbidden.

        HTTP metadata is retained as HTTP metadata, never publication evidence.
        A failed fetch may retain a null payload and empty normalized records.
        Network/client code must enforce provider policy before invoking this method.
        """
        parsed = urlparse(source_url)
        sensitive = {'api_key', 'apikey', 'key', 'token', 'access_token', 'authorization', 'signature'}
        if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password or sensitive.intersection(k.lower() for k in parse_qs(parsed.query)):
            raise ValueError('credential-free HTTPS source reference required')
        if not isinstance(source_id, str) or not source_id.strip():
            raise ValueError('source identifier required')
        if isinstance(http_status, bool) or not isinstance(http_status, int) or not 100 <= http_status <= 599:
            raise ValueError('HTTP status required')
        if payload is not None and (not isinstance(payload, bytes) or len(payload) > 5_000_000):
            raise ValueError('payload must be bounded bytes')
        if not isinstance(records, list):
            raise ValueError('normalized records must be a list')
        if (payload is None or http_status >= 400) and records:
            raise ValueError('failed/absent source cannot create observations')
        forbidden = {'source_id', 'source_url', 'first_observed_time', 'acquisition_time', 'raw_payload_hash'}
        with self._locked():
            acquired = datetime.now(timezone.utc).isoformat()
            raw = RawStore(self.root).put(payload) if payload is not None else None
            observed = datetime.now(timezone.utc).isoformat()
            staged = []
            error = None
            try:
                for r in records:
                    if forbidden.intersection(r):
                        raise ValueError('source identity/clocks/hash are archive-owned; cannot backdate')
                    body = dict(r, source_id=source_id, source_url=source_url,
                                first_observed_time=observed, acquisition_time=acquired,
                                raw_payload_hash=raw['sha256'])
                    item = Observation(**body).validate()
                    if not item.provider_entity_id:
                        raise ValueError('raw provider entity ID required')
                    staged.append(item)
            except (ValueError, TypeError) as exc:
                error = str(exc)
            if not error:
                # Normalize the entire batch before any semantic write. Two
                # contradictory values for one stream at the same observation
                # instant are not an ordered revision sequence.
                batch_states = {}
                for item in staged:
                    body = item.to_dict()
                    stream = canonical({k: body[k] for k in ['source_id', 'canonical_entity_id', 'provider_entity_id', 'event_id', 'feature_id']})
                    state = canonical({k: v for k, v in body.items() if k not in ['first_observed_time', 'acquisition_time', 'raw_payload_hash', 'source_url', 'publication_time', 'revision_time', 'publication_evidence']})
                    if stream in batch_states and batch_states[stream] != state:
                        error = 'conflicting same-stream values within one normalization batch'
                        break
                    batch_states[stream] = state
            receipt = self._receipt({
                'archive_version': VERSION, 'source_id': source_id, 'source_url': source_url,
                'acquisition_time': acquired, 'first_observed_time': observed,
                'publication_time': None, 'http_status': http_status,
                'etag': etag, 'http_last_modified': http_last_modified, 'retry_after': retry_after,
                'source_schema_version': source_schema_version,
                'payload': raw, 'normalization_status': 'blocked' if error else 'validated',
                'normalization_error': error, 'normalized_record_count': len(staged) if not error else 0,
                'claimed_clock_metadata': [{k: r.get(k) for k in ['provider_entity_id', 'feature_id', 'publication_time', 'publication_evidence', 'revision_time', 'source_version']} for r in records if isinstance(r, dict)],
                'persistence_note': 'Receipt proves acquisition/normalization, not batch commit. Semantic writes commit individually; replay safely completes interrupted batches.',
                'failure_reason': failure_reason,
                'clock_note': 'Actual current local receipt; HTTP metadata is not publication time.'})
            if error:
                raise ValueError('normalization blocked; immutable raw/poll evidence retained: ' + error)
            store = CaptureStore(self.root / 'observations.sqlite')
            changes = []
            for item in staged:
                saved, changed = store.record(item)
                changes.append({'observation_id': saved['observation_id'], 'changed': changed})
            return {'receipt': receipt, 'payload': raw, 'observations': changes,
                    'changed_count': sum(c['changed'] for c in changes),
                    'poll_received_at': observed, 'scheduling_enabled': False,
                    'writes_to_git': False}

    def observations(self):
        with self._locked():
            return CaptureStore(self.root / 'observations.sqlite').read()

    def receipts(self):
        with self._locked():
            out = []
            for p in (self.root / 'poll_receipts').glob('*.json'):
                raw = p.read_bytes()
                if sha256(raw) != p.stem:
                    raise ValueError('immutable poll receipt corrupted')
                out.append(json.loads(raw))
            return sorted(out, key=lambda r: (r['acquisition_time'], r['first_observed_time']))

    def as_of(self, requests, **policy):
        for r in requests:
            if not r.get('cutoff') or utc(r['cutoff']) is None:
                raise ValueError('aware as-of cutoff required')
        names = {f.name for f in fields(Observation)}
        items = [Observation(**{k: v for k, v in r.items() if k in names}) for r in self.observations()]
        return as_of_join(requests, items, **policy)
