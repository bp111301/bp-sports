"""Frozen CFB scope and input identity gate; never repair inputs by guessing."""
from __future__ import annotations
import hashlib
import csv
import json
import math
from pathlib import Path

ALIASES = {'Louisiana Monroe': 'UL Monroe', 'Southern Mississippi': 'Southern Miss',
           'UT San Antonio': 'UTSA', 'Sam Houston State': 'Sam Houston',
           'Connecticut': 'UConn', 'UMass': 'Massachusetts'}
LABELS = {'supported': 'Supported', 'unsupported': 'Unsupported by current model',
          'temporarily_blocked': 'Temporarily blocked', 'awaiting_required_data': 'Awaiting required data',
          'prediction_available': 'Prediction available'}
def text(value):
    value = str(value).strip()
    return '' if value.lower() in ('none', 'nan', '<na>') else value

def identifier(value):
    value = text(value)
    try: return str(int(float(value))) if float(value).is_integer() else value
    except ValueError: return value

def team(value): return ALIASES.get(text(value), text(value))
def flag(value): return text(value).lower() in ('true', '1', '1.0', 'yes')
def pair(row): return team(row.get('home_team')), team(row.get('away_team'))
def result(state, row, reasons):
    return {'game_id': identifier(row.get('game_id')), 'state': state, 'label': LABELS[state], 'reasons': reasons}

def load_receipts(path):
    """Only authenticated archived feature observations may establish prior orientation."""
    path = Path(path)
    if not path.exists(): return []
    records = []
    for line in path.read_text().splitlines():
        if not line: continue
        record = json.loads(line); digest = record.pop('receipt_sha256', None)
        content = json.dumps(record, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError('Archived CFB input receipt integrity failure')
        records.append(record)
    return records

def load_identity_history(receipt_path, ledger_path):
    records = load_receipts(receipt_path)
    ledger = Path(ledger_path)
    if ledger.exists():
        with ledger.open(newline='') as stream:
            records.extend(dict(row) for row in csv.DictReader(stream))
    return records

def scope_reason(row):
    season_type = text(row.get('season_type')).lower()
    if season_type in ('postseason', 'post', 'bowl') or identifier(row.get('season_type_id')) == '3' or text(row.get('playoff_bowl_name')):
        return 'Frozen CFB V1 supports non-bowl FBS vs FBS games only; postseason is outside scope.'
    if not flag(row.get('fbs_game')):
        return 'Frozen CFB V1 supports FBS vs FBS games only.'
    return None

def validate_identity(raw, schedule, receipts=()):
    """Require independent event, ordered team names and provider IDs.

    A neutral event may legitimately change display order, but an independent
    schedule cannot validate which teams own archived Elo/efficiency values.
    Such transitions stay quarantined until upstream feature provenance is
    independently verified. No automatic swaps, sign flips or substitutions.
    """
    reasons = []
    if not schedule or identifier(raw.get('game_id')) != identifier(schedule.get('game_id')):
        reasons.append('event_identity_mismatch_or_missing_schedule')
        return reasons
    current = pair(raw); expected = pair(schedule)
    if not all(current) or current[0] == current[1] or current != expected:
        reasons.append('ordered_team_identity_conflict')
    if 'neutral_site' in raw and flag(raw.get('neutral_site')) != flag(schedule.get('neutral_site')):
        reasons.append('neutral_site_input_conflict')
    for side in ('home', 'away'):
        source_id = identifier(raw.get(side + '_team_id', raw.get(side + '_id')))
        actual_id = identifier(schedule.get(side + '_id'))
        if not source_id or not actual_id:
            reasons.append(side + '_canonical_team_id_unavailable')
        elif source_id != actual_id:
            reasons.append(side + '_canonical_team_id_conflict')
    for receipt in receipts:
        if identifier(receipt.get('game_id')) != identifier(raw.get('game_id')): continue
        before = pair(receipt)
        if before == current: continue
        if before == current[::-1] and flag(schedule.get('neutral_site')):
            reasons.append('neutral_orientation_changed_feature_ownership_unverified')
            vectors = receipt.get('feature_vectors', {})
            old = vectors.get('context', {}).get('elo_diff')
            try:
                new = float(raw['home_pregame_elo']) - float(raw['away_pregame_elo'])
                if math.isfinite(new) and old is not None and new * float(old) > 0:
                    reasons.append('elo_sign_retained_after_team_reversal')
            except (KeyError, ValueError, TypeError): pass
        else:
            reasons.append('archived_opponent_identity_conflict')
    return list(dict.fromkeys(reasons))

def classify_coverage(schedule_row, raw=None, prediction=None, receipts=()):
    reason = scope_reason(schedule_row)
    if reason: return result('unsupported', schedule_row, [reason])
    if raw is None: return result('awaiting_required_data', schedule_row, ['Required matchup-line inputs are not available.'])
    reasons = validate_identity(raw, schedule_row, receipts)
    if reasons: return result('temporarily_blocked', schedule_row, reasons)
    if prediction is not None:
        try:
            probability = float(prediction.get('home_win_prob'))
            valid_probability = math.isfinite(probability) and 0 <= probability <= 1
        except (TypeError, ValueError):
            valid_probability = False
        if not valid_probability:
            return result('temporarily_blocked', schedule_row, ['Forecast probability is missing or invalid.'])
        if identifier(prediction.get('game_id')) != identifier(schedule_row.get('game_id')) or pair(prediction) != pair(raw):
            return result('temporarily_blocked', schedule_row, ['Forecast event or ordered team identity conflicts with validated inputs.'])
        return result('prediction_available', schedule_row, [])
    return result('supported', schedule_row, ['Validated supported inputs; current forecast not yet available.'])

def filter_inputs(raw, schedule, receipts=()):
    """Return eligible rows and a separate quarantine/scope report before inference."""
    if raw.game_id.map(identifier).duplicated().any() or schedule.game_id.map(identifier).duplicated().any():
        raise ValueError('Duplicate CFB event IDs cannot be safely resolved')
    lookup = {identifier(r['game_id']): r for r in schedule.to_dict('records')}
    states = [classify_coverage(lookup.get(identifier(r['game_id']), {'game_id': r['game_id'], 'fbs_game': True}), r, receipts=receipts)
              if identifier(r['game_id']) in lookup else result('temporarily_blocked', r, ['Independent schedule event unavailable.'])
              for r in raw.to_dict('records')]
    return raw.loc[[s['state'] == 'supported' for s in states]].copy(), states
