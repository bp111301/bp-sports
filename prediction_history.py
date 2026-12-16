"""Append-only prediction lineage. Never edits a forecast or a model artifact.

Only a newly observed, validated pregame snapshot is accepted. Migration records
must be explicitly marked reconstructed; they never become prospective closings.
"""
import hashlib
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path
import fcntl


def timestamp(value):
    if isinstance(value, datetime):
        result = value
    else:
        result = datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('Timezone-aware timestamp required')
    return result.astimezone(timezone.utc)


def _id(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def read_events(path):
    path = Path(path)
    if not path.exists():
        return []
    events = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    seen = set()
    for event in events:
        event_id = event.get('event_id')
        body = {k: v for k, v in event.items() if k != 'event_id'}
        if event_id != _id(body) or event_id in seen:
            raise ValueError('Invalid or duplicated lineage event')
        seen.add(event_id)
    return events


def append_event(path, record):
    """Idempotent append under a process lock; malformed history fails closed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    event = dict(record, event_id=_id(record))
    with path.with_suffix(path.suffix + '.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        previous = read_events(path)
        for old in previous:
            if old['event_id'] == event['event_id']:
                return old, False
            if event.get('kind') == 'prediction' and old.get('kind') == 'prediction':
                identity=('sport','game_id','model_id','model_version','home_id','away_id')
                same_capture=(all(old.get(k)==event.get(k) for k in identity) and
                              timestamp(old['prediction_timestamp'])==timestamp(event['prediction_timestamp']))
                if same_capture:
                    if (old['predicted_winner'] != event['predicted_winner'] or
                            float(old['raw_probability']) != float(event['raw_probability'])):
                        raise ValueError('Conflicting forecast values share a canonical capture; review required')
                    # Preserve the first retained event and its source evidence.
                    # A migration replay or changed receipt hash is not a revision.
                    return old, False
                omit={'event_id','observed_at_utc'}
                if {k:v for k,v in old.items() if k not in omit} == {k:v for k,v in event.items() if k not in omit}:
                    return old, False
        with path.open('a') as target:
            target.write(json.dumps(event, sort_keys=True, allow_nan=False) + '\n')
            target.flush()
            os.fsync(target.fileno())
    return event, True


def accept_prediction(path, snapshot, *, observed_at, actual_start, saved_start=None, reconstructed=False):
    """Validate canonical identities and kickoff before accepting any revision.

    snapshot requires sport/game_id/model_id/model_version/home_id/away_id,
    predicted_winner (canonical team ID), raw_probability (winner probability),
    prediction_timestamp, validation_status='valid', and nonempty source.
    Source provenance must be a structured mapping, not an unverified label.
    """
    required = ('sport', 'game_id', 'model_id', 'model_version', 'home_id', 'away_id',
                'predicted_winner', 'prediction_timestamp', 'source', 'revision_reason')
    if any(not snapshot.get(key) for key in required):
        raise ValueError('Missing identity, model, timestamp or provenance')
    if not isinstance(snapshot['source'], dict) or not snapshot['source'].get('uri'):
        raise ValueError('Source URI required')
    if snapshot.get('validation_status') != 'valid':
        raise ValueError('Prediction input validation failed')
    if snapshot['home_id'] == snapshot['away_id'] or snapshot['predicted_winner'] not in (snapshot['home_id'], snapshot['away_id']):
        raise ValueError('Conflicting team identities')
    probability = float(snapshot['raw_probability'])
    if not math.isfinite(probability) or not 0 <= probability <= 1:
        raise ValueError('Invalid raw probability')
    observed = timestamp(observed_at)
    captured = timestamp(snapshot['prediction_timestamp'])
    cutoff = min(timestamp(actual_start), timestamp(saved_start or actual_start))
    if captured > observed or (not reconstructed and observed >= cutoff) or captured >= cutoff:
        raise ValueError('Late or future prediction cannot be accepted')
    existing = [e for e in read_events(path) if e.get('kind') == 'prediction' and
                all(e.get(k) == snapshot[k] for k in ('sport', 'game_id', 'model_id', 'model_version'))]
    if existing:
        cutoff = min(cutoff, *(timestamp(e['kickoff']) for e in existing))
        if not reconstructed and observed >= cutoff:
            raise ValueError('Existing kickoff lock prevents revision')
        if any((e['home_id'], e['away_id']) != (snapshot['home_id'], snapshot['away_id']) for e in existing):
            raise ValueError('Revision opponents or orientation changed; review required')
    body = {key: snapshot[key] for key in required}
    body.update(kind='prediction', schema_version=1, raw_probability=probability,
                validation_status='valid', kickoff=cutoff.isoformat(), observed_at_utc=observed.isoformat(),
                provenance_mode='reconstructed' if reconstructed else 'observed')
    # Persist the first observation clock; append_event deduplicates later polls.
    return append_event(path, body)


def record_result(path, *, sport, game_id, model_id, model_version, result_id,
                  winning_team_id, source, verified_at, grade):
    if not source or grade not in ('won', 'lost', 'push', 'void'):
        raise ValueError('Verified source and explicit grade required')
    events = read_events(path)
    rows = [e for e in events if e.get('kind') == 'prediction' and
            all(e.get(k) == v for k, v in dict(sport=sport, game_id=game_id,
                                             model_id=model_id, model_version=model_version).items())]
    if not rows or winning_team_id not in (rows[0]['home_id'], rows[0]['away_id']):
        raise ValueError('Result opponents do not match saved prediction')
    timestamp(verified_at)
    for old in events:
        if old.get('kind') == 'result' and old.get('sport') == sport and old.get('game_id') == game_id and old.get('model_id') == model_id and old.get('model_version') == model_version:
            if old['result_id'] == result_id and old['winning_team_id'] == winning_team_id and old['grade'] == grade:
                return old, False
            raise ValueError('Result already recorded; use versioned correction review')
    return append_event(path, dict(schema_version=1, kind='result', sport=sport,
        game_id=game_id, model_id=model_id, model_version=model_version,
        result_id=result_id, winning_team_id=winning_team_id, source=source,
        verified_at=verified_at, grade=grade))


def project_history(events, *, sport, game_id, model_id, model_version, now):
    rows = [e for e in events if all(e.get(k) == v for k, v in
        dict(sport=sport, game_id=game_id, model_id=model_id, model_version=model_version).items())]
    predictions = sorted((e for e in rows if e['kind'] == 'prediction'),
                         key=lambda e: (timestamp(e['prediction_timestamp']), e['event_id']))
    observed = [e for e in predictions if e['provenance_mode'] == 'observed']
    current = observed[-1] if observed else None
    closing = current if current and timestamp(now) >= timestamp(current['kickoff']) else None
    results = [e for e in rows if e['kind'] == 'result']
    return dict(original=predictions[0] if predictions else None,
                revisions=predictions[1:], current=current, closing=closing,
                results=results, result=results[-1] if results else None)
