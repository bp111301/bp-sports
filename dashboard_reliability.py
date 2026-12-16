"""Derived reliability labels shared by cards and analysis; never edits forecasts."""
import math


def assessment(sport, row):
    source = dict(row.get('details') or row)
    if sport=='CFB':
        from registry_status_ui import load_identity_quarantines
        from identity_quarantine import quarantine_for_game
        registry,_=load_identity_quarantines()
        incident=quarantine_for_game(registry,'cfb',row.get('game_id',source.get('game_id'))) if registry is not None else None
        if incident:
            return dict(label=incident['label'],show_probability=False,reasons=[incident['reason']],state='identity_review')
    if sport != 'NHL':
        validation = source.get('input_validation')
        if not isinstance(validation,dict):validation={}
        if validation.get('state') in ('temporarily_blocked', 'input_validation_failed', 'identity_review', 'unsupported'):
            return dict(label='Unsupported by current model' if validation['state']=='unsupported' else 'Input validation failed', show_probability=False,
                        reasons=validation.get('reasons', []), state=validation['state'])
        return dict(label='Saved model estimate', show_probability=True, reasons=[], state='saved')
    from prediction_reliability import assess_nhl_prediction
    from nhl_ui import audit_note
    raw = {**source, 'game_id': row.get('game_id', source.get('game_id')),
           'home_team': row.get('home', source.get('home_team')),
           'away_team': row.get('away', source.get('away_team')),
           'home_win_prob': row.get('p', source.get('home_win_prob'))}
    return assess_nhl_prediction(raw, source.get('feature_snapshot'), source.get('provenance'),
                                 audit_note(raw['game_id'], source.get('bundle_sha256')))


def probability_label(sport, row, probability):
    state = assessment(sport, row)
    return f'{probability:.1%}' if state['show_probability'] else state['label']


def lineage(row, now=None):
    """Describe only evidence actually retained; never invent a closing forecast."""
    import pandas as pd
    source = row.get('details') or row
    home = row.get('home', source.get('home_team'))
    away = row.get('away', source.get('away_team'))
    raw = source.get('original_home_win_prob')
    original = None
    try:
        if math.isfinite(float(raw)) and 0 <= float(raw) <= 1:
            p = float(raw)
            original = dict(pick=home if p >= .5 else away, probability=max(p, 1-p),
                            captured_at_utc=source.get('original_snapshot_captured_at_utc'))
    except (TypeError, ValueError):
        pass
    now = pd.Timestamp.now(tz='UTC') if now is None else pd.Timestamp(now)
    start = pd.to_datetime(row.get('start', source.get('kickoff_utc', source.get('start_time_utc'))), utc=True, errors='coerce')
    label = 'Closing saved forecast' if pd.notna(start) and now >= start else 'Current pregame forecast'
    if not source.get('display_uses_latest_pregame'):
        label = 'Original saved forecast · closing revision unavailable'
    return dict(original=original, display_label=label)


def score_correction(sport, row, corrections=None):
    """Return verified final-score overlay; result counts/grades stay original."""
    if sport not in ('NBA', 'CBB'):
        return None
    source = row.get('details') or row
    home_id = source.get('home_team_id', source.get('home_id'))
    away_id = source.get('away_team_id', source.get('away_id'))
    home = source.get('actual_home_score', source.get('home_score'))
    away = source.get('actual_away_score', source.get('away_score'))
    if any(value is None for value in (home_id, away_id, home, away)):
        return None
    try:
        def ident(value):
            return str(int(float(value)))
        home_id, away_id = ident(home_id), ident(away_id)
        from pipeline.result_corrections import project_scores
        original = dict(sport=sport, game_id=str(row.get('game_id', source.get('game_id'))),
                        scores={home_id:home,away_id:away})
        result = project_scores(original, load_corrections() if corrections is None else corrections)
        if result['correction_ids']:
            return dict(home_score=result['scores'][home_id], away_score=result['scores'][away_id],
                        correction_ids=result['correction_ids'],original_scores=result['original_scores'])
    except (ValueError, TypeError, KeyError):
        pass
    return None


# This small sidecar contains reviewed observations, never forecasts.
import streamlit as st
@st.cache_data(ttl=120, show_spinner=False)
def load_corrections():
    import json
    from pathlib import Path
    from urllib.request import Request, urlopen
    path='data/reliability/result_corrections.jsonl'
    try:
        with urlopen(Request('https://raw.githubusercontent.com/bp111301/bp-sports/main/'+path,
                             headers={'User-Agent':'BP-Sports-Reliability/1.0'}),timeout=4) as response:
            raw=response.read(1024*1024+1)
        if len(raw)>1024*1024:raise ValueError('Correction sidecar exceeds limit')
    except Exception:
        local=Path(__file__).parent/path
        if not local.exists():return []
        raw=local.read_bytes()
        if len(raw)>1024*1024:return []
    try:return [json.loads(line) for line in raw.decode().splitlines() if line.strip()]
    except (ValueError,UnicodeError):return []
