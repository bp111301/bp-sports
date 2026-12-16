"""Presentation-only assessments. Raw forecasts and model weights are never changed."""
from __future__ import annotations
import math

NHL_TEAMS = frozenset('ANA BOS BUF CAR CBJ CGY CHI COL DAL DET EDM FLA LAK MIN MTL NJD NSH NYI NYR OTT PHI PIT SEA SJS STL TBL TOR UTA VAN VGK WPG WSH'.split())

def _finite(value):
    try: return math.isfinite(float(value))
    except (ValueError, TypeError): return False

def assess_nhl_prediction(row, feature_snapshot=None, provenance=None, audit=None):
    """Return a reliability view without mutating the supplied forecast.

    feature_snapshot accepts either a flat frozen feature mapping or a paired
    receipt's {team_features: ...}. provenance must contain source hashes and a
    model bundle identity; absence is unknown evidence, never a clean bill.
    Distribution bounds, if supplied in provenance.feature_bounds, must come
    from a separately recorded reference, not the current game or outcomes.
    """
    raw = row.get('home_win_prob')
    reasons, failures, review = [], [], []
    if not _finite(raw) or not 0 <= float(raw) <= 1:
        failures.append('invalid_probability')
    home, away = str(row.get('home_team', '')).upper(), str(row.get('away_team', '')).upper()
    if home not in NHL_TEAMS or away not in NHL_TEAMS or home == away:
        failures.append('invalid_team_identity')
    features = feature_snapshot
    if isinstance(features, dict) and 'team_features' in features:
        features = features['team_features']
    if not isinstance(features, dict) or not features:
        reasons.append('feature_snapshot_unavailable')
    else:
        if not _finite(features.get('pp_rate_20_diff')):
            failures.append('missing_or_invalid_power_play_statistics')
        elif not -1 <= float(features['pp_rate_20_diff']) <= 1:
            failures.append('impossible_power_play_rate_difference')
        if any(value is not None and not _finite(value) for value in features.values()):
            failures.append('invalid_model_inputs')
        if any(value is None for value in features.values()):
            reasons.append('missing_model_inputs')
        for name,value in features.items():
            if 'missing' in name.lower() and _finite(value) and float(value)>0:
                if 'pp_rate' in name.lower() or 'power_play' in name.lower():
                    failures.append('missing_or_imputed_power_play_statistics')
                else:
                    reasons.append('missing_model_inputs:'+name)
    source = provenance if isinstance(provenance,dict) else {}
    if not source.get('source_sha256') or not source.get('bundle_sha256'):
        reasons.append('source_provenance_unavailable')
    bounds = source.get('feature_bounds', {})
    if not isinstance(bounds,dict):
        failures.append('invalid_feature_reference_bounds');bounds={}
    if features and isinstance(features, dict):
        for name, limits in bounds.items():
            value = features.get(name)
            if not isinstance(limits,(list,tuple)) or len(limits)!=2 or not all(_finite(v) for v in limits) or float(limits[0])>float(limits[1]):
                failures.append('invalid_feature_reference_bounds:'+name);continue
            if _finite(value) and len(limits) == 2 and not float(limits[0]) <= float(value) <= float(limits[1]):
                review.append('unexpected_feature_distribution:' + name)
    issue = audit if isinstance(audit,dict) else {}
    if 'games' in issue:
        issue = issue['games'].get(str(row.get('game_id')), {})
    if issue.get('issue'):
        failures.append('documented_input_incident:' + str(issue['issue']))
    if _finite(raw) and 0 <= float(raw) <= 1 and max(float(raw), 1-float(raw)) >= .9:
        review.append('extreme_probability_unreliable_in_frozen_model_audit')
    if failures:
        state, label = 'input_validation_failed', 'Confidence unavailable'
    elif review:
        state, label = 'under_review', 'Prediction under review'
    elif reasons:
        state, label = 'limited_data', 'Limited data'
    else:
        state, label = 'validated', 'Inputs validated'
    return {'state': state, 'label': label, 'reasons': failures + review + reasons,
            'show_probability': state == 'validated', 'raw_probability': raw}
