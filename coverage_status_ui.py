"""Bounded CFB coverage delivery and pure schedule-only UI adapters."""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo
import streamlit as st

COVERAGE_PATH = Path(__file__).parent / 'data/cfb/input_receipts/coverage.json'
COVERAGE_URL = 'https://raw.githubusercontent.com/bp111301/bp-sports/main/data/cfb/input_receipts/coverage.json'
COVERAGE_LIMIT = 1024 * 1024
STATES = frozenset(('supported', 'unsupported', 'temporarily_blocked', 'awaiting_required_data', 'prediction_available'))

def _id(value):
    value = str(value)
    try: return str(int(float(value))) if float(value).is_integer() else value
    except ValueError: return value

def parse_coverage(raw):
    """Validate a bounded producer document, including unique canonical events."""
    if len(raw) > COVERAGE_LIMIT: raise ValueError('CFB coverage exceeds response limit')
    value = json.loads(raw)
    if not isinstance(value, dict) or not isinstance(value.get('games'), list):
        raise ValueError('CFB coverage classifications unavailable')
    seen = set()
    for game in value['games']:
        if not isinstance(game, dict) or game.get('state') not in STATES:
            raise ValueError('Invalid CFB coverage classification')
        gid = _id(game.get('game_id', ''))
        if not gid or gid in seen or not isinstance(game.get('reasons'), list):
            raise ValueError('Invalid or duplicate CFB coverage event')
        seen.add(gid)
    return value

def coverage_delivery(report, source, reason=None, now=None):
    """Freshness describes the coverage observation, never a forecast capture."""
    now = now or datetime.now(timezone.utc)
    if isinstance(now, str): now = datetime.fromisoformat(now.replace('Z', '+00:00'))
    checked = None
    try:
        checked = datetime.fromisoformat(str(report.get('checked_at_utc')).replace('Z', '+00:00'))
        if checked.tzinfo is None: checked = None
    except (ValueError, TypeError): pass
    stale = checked is None or checked > now or now - checked > timedelta(hours=12)
    return {**report, '_delivery': {'source': source, 'checked_at_utc': report.get('checked_at_utc'),
            'stale': stale, 'reason': reason, 'cache_ttl_seconds': 120}}

@st.cache_data(ttl=120, show_spinner=False)
def load_cfb_coverage():
    """Fetch the actual capture producer path; bounded fallback is labeled."""
    error = None
    try:
        request = Request(COVERAGE_URL, headers={'User-Agent': 'BP-Sports-Coverage/2.0'})
        with urlopen(request, timeout=8) as response:
            report = parse_coverage(response.read(COVERAGE_LIMIT + 1))
        return coverage_delivery(report, 'remote_main')
    except Exception as exc:
        error = type(exc).__name__
    try:
        with COVERAGE_PATH.open('rb') as stream:
            report = parse_coverage(stream.read(COVERAGE_LIMIT + 1))
        return coverage_delivery(report, 'local_fallback', 'Remote coverage unavailable: ' + error)
    except Exception:
        return coverage_delivery({'games': []}, 'unavailable', 'CFB coverage could not be independently loaded')

def cfb_game_status(report, game_id):
    """Copy one event's classification; no forecast fields are synthesized."""
    for game in (report or {}).get('games', []):
        if _id(game.get('game_id')) == _id(game_id):
            return {**game, 'coverage_stale': bool((report or {}).get('_delivery', {}).get('stale', True)),
                    'coverage_source': (report or {}).get('_delivery', {}).get('source', 'unverified')}
    return None

def unsupported_cfb_games(report, selected_date=None):
    """Return source schedule games outside scope, optionally by Central date.

    Older producer documents without independently sourced team/time metadata
    cannot produce a schedule card; their classifications remain queryable.
    """
    games = []
    for game in (report or {}).get('games', []):
        if game.get('state') != 'unsupported' or not game.get('home_team') or not game.get('away_team'):
            continue
        try:
            start = datetime.fromisoformat(str(game.get('start_time_utc')).replace('Z', '+00:00'))
            if start.tzinfo is None: continue
        except (ValueError, TypeError): continue
        if selected_date is not None and start.astimezone(ZoneInfo('America/Chicago')).date().isoformat() != str(selected_date):
            continue
        games.append(cfb_game_status(report, game['game_id']))
    return sorted(games, key=lambda game: (game['start_time_utc'], _id(game['game_id'])))
