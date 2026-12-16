"""Build derivative coverage/lineage from verified normalized inputs; no fetching.

Input: schedule/predictions, optional score_feed/scope and saved_rows/identities.
Only explicit observations can create history; saved rows never backfill it.
"""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prediction_history import accept_prediction, project_history, read_events
from prediction_coverage import build_registry, adapt_score_feed, adapt_saved_rows


def write_changed(path, value):
    raw = json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n'
    if path.exists() and path.read_text() == raw:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix('.tmp')
    temp.write_text(raw)
    temp.replace(path)
    return True


def build(payload, output, now):
    output = Path(output)
    schedule = payload.get('schedule', [])
    if 'score_feed' in payload:
        scope = {(r['sport'], str(r['game_id'])): r for r in payload.get('scope', [])}
        schedule = adapt_score_feed(payload['score_feed'], scope=scope)
    predictions = payload.get('predictions', [])
    if 'saved_rows' in payload:
        identities = {(r['sport'], str(r['game_id'])): r for r in payload.get('identities', [])}
        predictions = adapt_saved_rows(payload['saved_rows'], identities=identities)
    history_path = output / 'history.jsonl'
    for item in payload.get('observations', []):
        accept_prediction(history_path, item['snapshot'], observed_at=item['observed_at'],
                          actual_start=item['actual_start'], saved_start=item.get('saved_start'),
                          reconstructed=item.get('reconstructed', False))
    registry = build_registry(schedule, predictions, now=now)
    events = read_events(history_path)
    projections = {}
    for event in events:
        key = ':'.join(str(event[k]) for k in ('sport', 'game_id', 'model_id', 'model_version'))
        if key not in projections:
            view = project_history(events, now=now, **{k: event[k] for k in ('sport', 'game_id', 'model_id', 'model_version')})
            def summary(record):
                return {k: record[k] for k in ('event_id', 'prediction_timestamp', 'predicted_winner', 'raw_probability', 'provenance_mode') if k in record} if record else None
            projections[key] = dict(original=summary(view['original']), current=summary(view['current']),
                closing=summary(view['closing']), revision_count=len(view['revisions']),
                result=view['result'])
    for sport in ('NFL', 'CFB', 'NBA', 'NHL', 'CBB'):
        write_changed(output / sport.lower() / 'coverage.json', dict(schema_version=1,
            games=[g for g in registry['games'] if g['sport'] == sport]))
    write_changed(output / 'projection.json', dict(schema_version=1, games=projections))
    return registry


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True)
    parser.add_argument('--output', default='data/reliability')
    parser.add_argument('--now', required=True)
    args = parser.parse_args()
    build(json.loads(Path(args.input).read_text()), args.output, args.now)
