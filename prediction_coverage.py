"""Derived schedule coverage with explicit missing reasons, never backfills picks.

Adapters must supply verified canonical sport/game and team identifiers. Unknown
scope is blocked rather than guessed. Registry is presentation/operations data.
"""
from prediction_history import timestamp

SPORTS = frozenset(('NFL', 'CFB', 'NBA', 'NHL', 'CBB'))


def build_registry(schedule, predictions, *, now):
    indexed = {}
    for pick in predictions:
        indexed.setdefault((pick['sport'].upper(), str(pick['game_id'])), []).append(pick)
    records = []
    seen = set()
    for game in schedule:
        sport, gid = game['sport'].upper(), str(game['game_id'])
        if sport not in SPORTS or (sport, gid) in seen:
            raise ValueError('Unknown sport or duplicated schedule event')
        seen.add((sport, gid))
        state, reason = 'awaiting_required_data', 'No validated pregame prediction recorded'
        picks = indexed.get((sport, gid), [])
        identity = bool(game.get('home_id') and game.get('away_id') and game['home_id'] != game['away_id'])
        if not identity or game.get('identity_status') != 'verified':
            state, reason = 'identity_review', 'Canonical event and opponent identities require verification'
        elif game.get('status') in ('postponed', 'cancelled'):
            state, reason = game['status'], 'Official schedule status: ' + game['status']
        elif game.get('supported') is False or (sport == 'CFB' and str(game.get('season_type')).lower() in ('3', 'postseason', 'bowl')):
            state, reason = 'unsupported', game.get('scope_reason') or 'Outside frozen model scope'
        elif game.get('supported') is not True:
            state, reason = 'temporarily_blocked', 'Model scope has not been verified'
        elif any(p.get('home_id') != game['home_id'] or p.get('away_id') != game['away_id'] for p in picks):
            state, reason = 'identity_review', 'Saved opponents or orientation differ from verified schedule'
        elif game.get('blocked_reason'):
            state, reason = 'temporarily_blocked', game['blocked_reason']
        elif picks:
            valid = [p for p in picks if p.get('validation_status') == 'valid']
            if valid:
                if game.get('status') == 'final':
                    state = 'graded' if game.get('graded') else 'pending_grading'
                    reason = 'Saved grading confirmed' if game.get('graded') else 'Final score available; saved grading pending'
                else:
                    state, reason = 'prediction_available', 'Validated saved prediction available'
            else:
                state, reason = 'temporarily_blocked', 'Saved prediction failed input validation'
        elif timestamp(game['start_time']) <= timestamp(now):
            state, reason = 'historical_gap', 'No prospective forecast saved before kickoff; no backfill permitted'
        records.append(dict(game, sport=sport, game_id=gid, coverage_state=state,
                            coverage_reason=reason, prediction_count=len(picks)))
    return dict(schema_version=1, games=records)


def adapt_score_feed(feed, *, scope):
    """Adapt existing game_status/live_scores records without claiming new trust.

    scope maps (sport, game_id) to independently verified registry metadata:
    home_id, away_id, identity_status, supported, season_type and scope_reason.
    Existing score labels alone are insufficient to validate model identities.
    """
    games = feed.get('games', feed)
    games = games.values() if isinstance(games, dict) else games
    rows = []
    for game in games:
        sport, gid = game['sport'].upper(), str(game['game_id'])
        metadata = scope.get((sport, gid), {})
        rows.append(dict(metadata, sport=sport, game_id=gid,
            home_team=game.get('home_team'), away_team=game.get('away_team'),
            start_time=game['start_time_utc'],
            status='cancelled' if game.get('state') == 'canceled' else game.get('state', 'scheduled'),
            source=game.get('source_url'), source_checked_at=game.get('checked_at_utc')))
    return rows


def adapt_saved_rows(rows, *, identities):
    """Adapt overview_ui.prepare's unified rows for all five sport feeds.

    identities maps canonical (sport, game_id) to verified home_id/away_id and
    model_id/model_version/source. No names are guessed into canonical IDs.
    This function supplies coverage only; it does not create prospective events.
    """
    result = []
    for row in rows:
        key = (row['sport'].upper(), str(row['game_id']))
        metadata = identities.get(key, {})
        valid = metadata.get('identity_status') == 'verified' and metadata.get('input_validation_status') == 'valid'
        result.append(dict(metadata, sport=key[0], game_id=key[1],
            validation_status='valid' if valid else 'under_review',
            prediction_timestamp=str(row.get('created', '')),
            raw_probability=row.get('p'), graded=bool(row.get('settled', False))))
    return result
