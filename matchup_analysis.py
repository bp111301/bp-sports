"""Editorial analysis of verified past results. Never generates a probability."""
import math
import pandas as pd
from preview_data import team, game_id, stamp

CLOSE_MARGIN = {'NFL': 8, 'CFB': 8, 'NBA': 5, 'CBB': 5, 'NHL': 1}


def _number(value):
    if isinstance(value, bool):
        return None
    try:
        value = float(value)
        return value if math.isfinite(value) else None
    except (ValueError, TypeError):
        return None


def _score(value):
    value = _number(value)
    return value if value is not None and value >= 0 and value.is_integer() else None


def _earlier(start, context):
    at, cutoff, kickoff = (stamp(value) for value in (start, context.get('cutoff_utc'), context.get('start_time_utc')))
    return (pd.notna(at) and pd.notna(cutoff) and pd.notna(kickoff) and at < cutoff < kickoff
            and at.tz_convert('America/New_York').date() < cutoff.tz_convert('America/New_York').date())


def recent_results(form, sport, name, context):
    """A bounded copy of earlier-date results, with scores/outcomes checked anew."""
    candidates = form.get('recent_games') or ([form['last']] if form.get('last') else [])
    found = {}
    for raw in candidates:
        scored, allowed = _score(raw.get('for')), _score(raw.get('against'))
        opponent = raw.get('opponent')
        if scored is None or allowed is None or not opponent or not _earlier(raw.get('start'), context):
            continue
        if team(sport, opponent) == team(sport, name):
            continue
        if raw.get('home') is not None or raw.get('away') is not None:
            home, away = team(sport, raw.get('home')), team(sport, raw.get('away'))
            if {home, away} != {team(sport, name), team(sport, opponent)}:
                continue
            if 'home_score' in raw or 'away_score' in raw:
                expected = (raw.get('home_score'), raw.get('away_score')) if home == team(sport, name) else (raw.get('away_score'), raw.get('home_score'))
                if (_score(expected[0]), _score(expected[1])) != (scored, allowed):
                    continue
        identity = game_id(raw['game_id']) if raw.get('game_id') is not None else str(raw['start']) + ':' + str(opponent)
        if identity == game_id(context.get('game_id')):
            continue
        found[identity] = {**raw, 'for': scored, 'against': allowed, 'opponent': team(sport, opponent),
                           'outcome': 'W' if scored > allowed else 'L' if scored < allowed else 'T'}
    return sorted(found.values(), key=lambda g: stamp(g['start']), reverse=True)[:5]


def _season(form):
    keys = ('games', 'wins', 'losses', 'ties')
    values = [_score(form.get(k, 0)) for k in keys]
    scored, allowed = _number(form.get('scored_per_game')), _number(form.get('allowed_per_game'))
    if any(v is None for v in values) or not values[0] or sum(values[1:]) != values[0]:
        return None
    if scored is None or allowed is None or min(scored, allowed) < 0:
        return None
    return {**dict(zip(keys, (int(v) for v in values))), 'scored': scored, 'allowed': allowed,
            'margin': scored - allowed}


def result_record(games):
    wins, losses, ties = [sum(g['outcome'] == outcome for g in games) for outcome in ('W', 'L', 'T')]
    return f'{wins}–{losses}' + (f'–{ties}' if ties else '')


def _season_record(form):
    return f"{form['wins']}–{form['losses']}" + (f"–{form['ties']}" if form['ties'] else '')


def _date(value):
    return stamp(value).tz_convert('America/Chicago').strftime('%b %-d, %Y')


def _means(games):
    scored = sum(g['for'] for g in games) / len(games)
    allowed = sum(g['against'] for g in games) / len(games)
    return scored, allowed, scored - allowed


def checked_meetings(sport, row, context):
    pair = {team(sport, row['home_team']), team(sport, row['away_team'])}
    found = {}
    for g in context.get('previous_meetings', []):
        h, a = _score(g.get('home_score')), _score(g.get('away_score'))
        if h is None or a is None or not _earlier(g.get('start'), context):
            continue
        if {team(sport, g.get('home')), team(sport, g.get('away'))} != pair:
            continue
        identity = game_id(g.get('game_id'))
        if identity == game_id(row['game_id']):
            continue
        found[identity] = {**g, 'home_score': h, 'away_score': a}
    return sorted(found.values(), key=lambda g: stamp(g['start']), reverse=True)[:3]


def analysis_sections(sport, row, context):
    """Return story sections whose statements can be traced to the saved context."""
    if not context:
        return []
    away, home = str(row['away_team']), str(row['home_team'])
    forms = {away: context.get('away_form') or {}, home: context.get('home_form') or {}}
    season = {name: _season(form) for name, form in forms.items()}
    recent = {name: recent_results(form, sport, name, context) for name, form in forms.items()}
    unit = 'goals' if sport == 'NHL' else 'points'
    sections = []

    def add(title, *paragraphs):
        sections.append({'title': title, 'paragraphs': list(paragraphs)})

    af, hf = season[away], season[home]
    if af and hf:
        difference = af['margin'] - hf['margin']
        if abs(difference) < (0.5 if sport == 'NHL' else 3):
            hook = 'The scoring margins leave little separation'
            contrast = f"Their average margins sit close together: {away} at {af['margin']:+.1f} {unit} per game and {home} at {hf['margin']:+.1f}."
        else:
            stronger, other = (away, home) if difference > 0 else (home, away)
            hook = f'A scoring gap for {other} to close'
            contrast = f"{stronger} carries the better average scoring margin, {season[stronger]['margin']:+.1f} {unit} per game, compared with {other}’s {season[other]['margin']:+.1f}. That gap is the first question this matchup asks."
        add(hook, f"{away} brings a {_season_record(af)} record over {af['games']} verified regular-season games; {home} is {_season_record(hf)} over {hf['games']}. {contrast}")
        attack, defense = (away, home) if af['scored'] >= hf['scored'] else (home, away)
        ap, dp = season[attack], season[defense]
        if abs(af['scored'] - hf['scored']) < 0.05:
            add('Similar scoring, different defensive tests',
                f"Their scoring averages are nearly level: {away} at {af['scored']:.1f} {unit} and {home} at {hf['scored']:.1f}. The defensive side gives a different comparison: {away} allows {af['allowed']:.1f} per game and {home} allows {hf['allowed']:.1f}.")
        else:
            add(f'{attack}’s scoring meets {defense}’s defense',
                f"The higher-scoring side is {attack}, averaging {ap['scored']:.1f} {unit}. Across the other schedule, {defense} has allowed {dp['allowed']:.1f} per game. In the other direction, {defense} scores {dp['scored']:.1f}, while {attack} concedes {ap['allowed']:.1f}. Those two exchanges give the game its central contrast.")
    else:
        lines = []
        for name in (away, home):
            form = season[name]
            lines.append(f"{name} is {_season_record(form)} over {form['games']} sourced games, averaging {form['scored']:.1f} {unit} scored and {form['allowed']:.1f} allowed." if form else f"Earlier-date season results for {name} are unavailable in this saved context.")
        add('The available picture', *lines)

    recent_lines = []
    for name in (away, home):
        games = recent[name]
        if not games:
            continue
        n = len(games)
        scored, allowed, margin = _means(games)
        line = f"{name} is {result_record(games)} in {n} across its most recent sourced games, averaging {scored:.1f} {unit} for and {allowed:.1f} against: a {margin:+.1f} average margin."
        form = season[name]
        if n >= 3 and form and form['games'] > n:
            shift = margin - form['margin']
            if abs(shift) >= 0.1:
                line += f" That recent margin is {abs(shift):.1f} {unit} {'better' if shift > 0 else 'worse'} than its full-season average of {form['margin']:+.1f}."
        latest = games[0]
        outcome = {'W': 'win', 'L': 'loss', 'T': 'tie'}[latest['outcome']]
        line += f" The latest result was a {latest['for']:g}–{latest['against']:g} {outcome} against {latest['opponent']} on {_date(latest['start'])}."
        if n < 3:
            line += f' Only {n} recent scored result'+(' is' if n == 1 else 's are')+' available in this window.'
        elif all(g['outcome'] == 'W' for g in games):
            line += f' All {n} games in that recent window were wins.'
        elif all(g['outcome'] == 'L' for g in games):
            line += f' All {n} games in that recent window were losses.'
        recent_lines.append(line)
    if recent_lines:
        reversal = False
        if af and hf and len(recent[away]) >= 3 and len(recent[home]) >= 3:
            reversal = (af['margin'] - hf['margin']) * (_means(recent[away])[2] - _means(recent[home])[2]) < 0
        add('Recent form changes the conversation' if reversal else 'How they arrive', *recent_lines)

    threshold = CLOSE_MARGIN[sport]
    close_lines = []
    for name in (away, home):
        games = recent[name]
        if len(games) < 3:
            continue
        close = [g for g in games if abs(g['for'] - g['against']) <= threshold]
        if close:
            close_lines.append(f"{name} has {len(close)} final margin{'s' if len(close) != 1 else ''} of {threshold} {'goal' if sport == 'NHL' else 'point'}{'s' if threshold != 1 else ''} or fewer in that {len(games)}-game window, with a {result_record(close)} record in those finishes.")
        else:
            close_lines.append(f"None of {name}’s last {len(games)} sourced games finished within {threshold} {'goal' if sport == 'NHL' else 'points'}.")
    if close_lines:
        add('What the final margins reveal', ' '.join(close_lines))

    by_opponent = {}
    for name in (away, home):
        by_opponent[name] = {}
        for g in recent[name]:
            by_opponent[name].setdefault(team(sport, g['opponent']), g)
    common = set(by_opponent[away]) & set(by_opponent[home])
    if common:
        opponent = max(sorted(common), key=lambda name: min(stamp(by_opponent[away][name]['start']), stamp(by_opponent[home][name]['start'])))
        first, second = by_opponent[away][opponent], by_opponent[home][opponent]
        add(f'A shared opponent: {opponent}',
            f"Both recent windows include {opponent}. {away} recorded {first['for']:g}–{first['against']:g} on {_date(first['start'])}; {home} recorded {second['for']:g}–{second['against']:g} on {_date(second['start'])}. The two scorelines give a common reference point within the checked recent windows.")

    meetings = checked_meetings(sport, row, context)
    if meetings:
        last = meetings[0];h, a = last['home_score'], last['away_score']
        if h == a:
            line = f"Their most recent verified meeting finished {h:g}–{a:g} on {_date(last['start'])}."
        else:
            winner, loser = (last['home'], last['away']) if h > a else (last['away'], last['home'])
            line = f"{winner} beat {loser} {max(h,a):g}–{min(h,a):g} on {_date(last['start'])}, their most recent verified meeting in the available window."
        if len(meetings) > 1:
            wins = {team(sport, away): 0, team(sport, home): 0};ties = 0
            for g in meetings:
                if g['home_score'] == g['away_score']:
                    ties += 1
                else:
                    wins[team(sport, g['home'] if g['home_score'] > g['away_score'] else g['away'])] += 1
            line += f" Across {len(meetings)} checked meetings, {away} has {wins[team(sport, away)]} wins and {home} has {wins[team(sport, home)]}" + (f', with {ties} ties' if ties else '') + '.'
        line += ' The available history is a limited window of this matchup.'
        add('Their last meeting adds context', line)

    if af and hf:
        best, other = (away, home) if af['scored'] >= hf['scored'] else (home, away)
        games = recent[best]
        if len(games) >= 3:
            low, high = min(g['for'] for g in games), max(g['for'] for g in games)
            reached = sum(g['for'] >= season[best]['scored'] for g in games)
            checkpoints = f"{best}’s recent scoring has ranged from {low:g} to {high:g} {unit}; {reached} of those {len(games)} games reached its full-season scoring average of {season[best]['scored']:.1f}. {other}’s season allowance is {season[other]['allowed']:.1f}. How much of that scoring range carries into this matchup is a useful question to follow."
        else:
            checkpoints = f"The full-game checkpoints are {away}’s {af['scored']:.1f} {unit} scored against {home}’s {hf['allowed']:.1f} allowed, and {home}’s {hf['scored']:.1f} scored against {away}’s {af['allowed']:.1f} allowed."
        add('The numbers to watch', checkpoints)
    return sections
