"""Latest eligible pregame CFB forecasts, with an immutable kickoff lock."""
import hashlib
import json
import math
import pandas as pd


def stamp(value):
    return pd.to_datetime(value, utc=True, errors='coerce')


def build_display(receipts, ledger, schedule, previous, now, bundle_sha):
    now = stamp(now)
    games = dict(previous.get('games', {}))
    originals = {str(int(r['game_id'])): r for r in ledger}
    fixtures = {str(int(r['game_id'])): r for r in schedule}
    for receipt in receipts:
        record = dict(receipt)
        digest = record.pop('receipt_sha256')
        encoded = json.dumps(record, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
        if hashlib.sha256(encoded).hexdigest() != digest:
            raise ValueError('CFB receipt hash mismatch')
        gid = str(record['game_id'])
        original = originals.get(gid)
        fixture = fixtures.get(gid)
        if not original or not fixture or record.get('bundle_sha256') != bundle_sha:
            continue
        cutoff = stamp(fixture.get('start_date'))
        saved = games.get(gid)
        # Existing entries freeze at their last verified kickoff. Never backfill
        # a different displayed prediction for games already underway.
        if pd.isna(cutoff) or now >= cutoff or (saved and now >= stamp(saved['kickoff_utc'])):
            continue
        created = stamp(record['forecast_captured_at_utc'])
        observed = stamp(record['observed_at_utc'])
        receipt_start = stamp(record['kickoff_utc'])
        if any(pd.isna(t) for t in (created, observed, receipt_start)):
            continue
        if not created <= observed <= now or not observed < min(cutoff, receipt_start):
            continue
        if {record['home_team'], record['away_team']} != {original['home_team'], original['away_team']}:
            raise ValueError('CFB display team mismatch')
        # A verified display order cannot establish ownership of archived features.
        # Unresolved reversals must never become a new accepted display revision.
        if (record['home_team'], record['away_team']) != (original['home_team'], original['away_team']):
            continue
        probability = float(record['home_win_prob'])
        if not math.isfinite(probability) or not 0 <= probability <= 1:
            raise ValueError('Invalid CFB display probability')
        if record['home_team'] != original['home_team']:
            probability = 1 - probability
        if saved and created <= stamp(saved['captured_at_utc']):
            continue
        games[gid] = dict(game_id=gid, home_team=original['home_team'], away_team=original['away_team'],
                          home_win_prob=probability, captured_at_utc=created.isoformat(),
                          observed_at_utc=observed.isoformat(), kickoff_utc=cutoff.isoformat(),
                          receipt_sha256=digest, bundle_sha256=bundle_sha,
                          input_validation_status=record.get('input_validation_status','unverified'))
    return dict(games=games)


def project_row(row, forecasts, now=None, verified_start=None):
    """Project the board only. Original record calculations keep their inputs."""
    result = dict(row)
    source = dict(result.get('details') or result)
    try:
        gid = str(int(result['game_id']))
    except (ValueError, TypeError):
        gid = str(result['game_id'])
    latest = forecasts.get('games', {}).get(gid)
    if not latest:
        return result
    home = result.get('home', result.get('home_team'))
    away = result.get('away', result.get('away_team'))
    if (latest['home_team'], latest['away_team']) != (home, away):
        return result
    now = stamp(now) if now is not None else pd.Timestamp.now(tz='UTC')
    created = stamp(latest['captured_at_utc'])
    observed = stamp(latest['observed_at_utc'])
    cutoff = stamp(latest['kickoff_utc'])
    actual_start = stamp(verified_start)
    if pd.notna(actual_start):
        cutoff = min(cutoff, actual_start)
    original_created = stamp(result.get('created', source.get('snapshot_created_utc')))
    if not created <= observed <= now or not observed < cutoff or created <= original_created:
        return result
    probability = float(latest['home_win_prob'])
    if not math.isfinite(probability) or not 0 <= probability <= 1:
        return result
    pick = home if probability >= .5 else away
    source.update(home_win_prob=probability, confidence=max(probability, 1-probability),
                  predicted_winner=pick, snapshot_created_utc=created.isoformat(),
                  original_snapshot_captured_at_utc=original_created.isoformat(),
                  original_home_win_prob=source.get('original_home_win_prob', result.get('p', source.get('home_win_prob'))),
                  display_uses_latest_pregame=True)
    if latest.get('input_validation_status') != 'valid':
        source['input_validation']={'state':'temporarily_blocked','reasons':['Archived display revision lacks independent input-validation evidence']}
    result.update(p=probability, home_win_prob=probability, confidence=max(probability, 1-probability),
                  predicted_winner=pick, created=created, snapshot_created_utc=created.isoformat())
    # Scores identify the actual winner independently of the original pick.
    winner = source.get('actual_winner')
    if winner in (home, away) and pd.notna(source.get('correct')):
        result['correct'] = int(pick == winner)
        source['correct'] = result['correct']
    if 'details' in row:
        result['details'] = source
    else:
        result.update(source)
    return result
