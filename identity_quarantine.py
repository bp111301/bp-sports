"""Exact historical identity quarantines; never authorize grading or input repair."""
from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import re

SCHEMA = 'bp_sports_identity_quarantines_v1'
IDENTITY_ERROR = 'Official settlement identity mismatch'

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)

def digest(value): return hashlib.sha256(canonical(value).encode()).hexdigest()

def _sha(value): return isinstance(value, str) and re.fullmatch('[0-9a-f]{64}', value) is not None

def _stamp(value):
    value = datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    if value.tzinfo is None: raise ValueError('Quarantine timestamp must include timezone')
    return value.astimezone(timezone.utc).isoformat()

def official_fingerprint(official):
    """Only normalized authoritative event fields, not mutable article content."""
    return {'game_id': int(official['game_id']), 'home_id': int(official['home_id']),
            'away_id': int(official['away_id']), 'start_time_utc': _stamp(official['start_time_utc']),
            'state': str(official['state']), 'home_score': float(official['home_score']),
            'away_score': float(official['away_score']),
            'header_event_id': str(official['header_event_id']),
            'competition_event_id': str(official['competition_event_id']),
            'neutral_site': official['neutral_site']}

def validate_quarantines(registry):
    """Fail closed on corruption, duplicate incidents, or unsafe lifecycle states."""
    if not isinstance(registry, dict) or registry.get('schema_version') != SCHEMA:
        raise ValueError('Invalid identity quarantine registry schema')
    payload = {key: value for key, value in registry.items() if key != 'registry_sha256'}
    if not _sha(registry.get('registry_sha256')) or digest(payload) != registry['registry_sha256']:
        raise ValueError('Identity quarantine registry integrity failure')
    incidents = registry.get('incidents')
    if not isinstance(incidents, list): raise ValueError('Invalid identity quarantine incidents')
    keys, ids = set(), set()
    for item in incidents:
        try:
            valid = (item['status'] == 'unresolved' and item['excluded_from_grading'] is True
                     and item['acknowledgment']['kind'] == 'operational_audit_quarantine_only'
                     and item['sport'] == 'cfb' and item['expected_error'] == IDENTITY_ERROR
                     and _sha(item['saved_forecast_event_sha256']) and bool(item['reason']))
            if not valid or item['forecast_key'] in keys or item['incident_id'] in ids:
                raise ValueError('Invalid identity quarantine lifecycle')
            saved, official = item['saved_identity'], official_fingerprint(item['official_identity'])
            if official != item['official_identity']: raise ValueError('Noncanonical official identity')
            if (int(saved['game_id']) != official['game_id'] or int(item['game_id']) != official['game_id']
                    or int(saved['home_id']) != official['away_id'] or int(saved['away_id']) != official['home_id']
                    or int(saved['home_id']) == int(saved['away_id'])
                    or _stamp(saved['start_time_utc']) != official['start_time_utc']
                    or official['state'] != 'STATUS_FINAL' or official['neutral_site'] is not True
                    or official['header_event_id'] != str(item['game_id'])
                    or official['competition_event_id'] != str(item['game_id'])):
                raise ValueError('Quarantine must identify the exact historical side reversal')
            acknowledged = _stamp(item['acknowledgment']['recorded_at_utc'])
            if not _stamp(saved['captured_at_utc']) < official['start_time_utc'] < acknowledged:
                raise ValueError('Quarantine must be acknowledged after historical kickoff')
            evidence = item['source_evidence']
            expected_url = 'https://site.api.espn.com/apis/site/v2/sports/football/college-football/summary?event=' + str(item['game_id'])
            if (evidence['url'] != expected_url or not _sha(evidence['sha256']) or evidence['neutral_site'] is not True
                    or evidence['header_event_id'] != str(item['game_id'])
                    or evidence['competition_event_id'] != str(item['game_id'])):
                raise ValueError('Invalid independent quarantine evidence')
            if not official['start_time_utc'] < _stamp(evidence['observed_at_utc']) <= acknowledged:
                raise ValueError('Invalid quarantine evidence timing')
            if digest(official) != item['official_identity_sha256']:
                raise ValueError('Quarantine official identity integrity failure')
        except (KeyError, TypeError, OverflowError) as exc:
            raise ValueError('Invalid identity quarantine incident') from exc
        keys.add(item['forecast_key']); ids.add(item['incident_id'])
    return registry

def load_quarantines(path):
    path = Path(path)
    if not path.exists():
        return {'schema_version': SCHEMA, 'incidents': [],
                'registry_sha256': digest({'schema_version': SCHEMA, 'incidents': []})}
    with path.open('rb') as stream: raw = stream.read(256 * 1024 + 1)
    if len(raw) > 256 * 1024: raise ValueError('Identity quarantine registry exceeds size limit')
    return validate_quarantines(json.loads(raw))

def match_identity_quarantine(registry, forecast, official, error=IDENTITY_ERROR):
    """Acknowledge an unchanged known blocker AFTER the original grader rejects.

    This never returns a settlement. Changed forecast bytes, identities, start,
    final scores, or source evidence return no match, leaving the error fatal.
    """
    validate_quarantines(registry)
    if str(error) != IDENTITY_ERROR: return None
    item = next((item for item in registry['incidents'] if item['forecast_key'] == forecast.get('forecast_key')), None)
    if item is None: return None
    try:
        if forecast.get('event_sha256') != item['saved_forecast_event_sha256']: return None
        payload = {key: value for key, value in forecast.items() if key != 'event_sha256'}
        if digest(payload) != item['saved_forecast_event_sha256']: return None
        saved = item['saved_identity']
        if (forecast['sport'] != item['sport'] or int(forecast['game_id']) != int(item['game_id'])
                or int(forecast['home_id']) != int(saved['home_id']) or int(forecast['away_id']) != int(saved['away_id'])
                or _stamp(forecast['start_time_utc']) != _stamp(saved['start_time_utc'])
                or _stamp(forecast['captured_at_utc']) != _stamp(saved['captured_at_utc'])): return None
        actual = official_fingerprint(official)
        if digest(actual) != item['official_identity_sha256'] or actual != item['official_identity']: return None
        source = official.get('source_receipt', {})
        if source.get('url') != item['source_evidence']['url'] or not _sha(source.get('sha256')): return None
        observed = _stamp(source['observed_at_utc'])
        if not _stamp(item['source_evidence']['observed_at_utc']) <= observed <= datetime.now(timezone.utc).isoformat(): return None
    except (KeyError, ValueError, TypeError, OverflowError): return None
    return {'incident_id': item['incident_id'], 'forecast_key': item['forecast_key'], 'sport': item['sport'],
            'game_id': item['game_id'], 'status': 'unresolved', 'excluded_from_grading': True,
            'reason': item['reason'], 'saved_forecast_event_sha256': item['saved_forecast_event_sha256'],
            'official_identity_sha256': item['official_identity_sha256'],
            'current_source_receipt': source,
            'acknowledgment_kind': item['acknowledgment']['kind']}

def quarantine_for_game(registry, sport, game_id):
    """Presentation warning only; never an instruction to grade or swap teams."""
    validate_quarantines(registry)
    item = next((item for item in registry['incidents'] if item['sport'] == str(sport).lower() and str(item['game_id']) == str(game_id)), None)
    if item is None: return None
    return {'incident_id': item['incident_id'], 'game_id': item['game_id'], 'state': 'temporarily_blocked',
            'status': 'unresolved', 'label': 'Historical prediction under review', 'show_probability': False,
            'excluded_from_grading': True, 'reason': item['reason']}
