"""Check arithmetic, sparse samples and pregame boundaries for editorial analysis."""
import copy
import pytest
from matchup_analysis import analysis_sections, recent_results, checked_meetings
from preview_data import game, profile
from tests.test_game_stories import fixture


def text_of(sections, title):
    return ' '.join(next(s['paragraphs'] for s in sections if s['title'] == title))


def test_recent_margin_change_and_scoring_range_use_actual_scores():
    row, context, _ = fixture()
    games = [game('CFB', 'old', row['home_team'], 'Other', '2026-10-01T19:00Z', 0, 20, True)]
    games += [game('CFB', str(i), row['home_team'], 'Other', f'2026-10-0{i+2}T19:00Z', 30, 10, True) for i in range(5)]
    context['home_form'] = profile(games, 'CFB', row['home_team'], context['cutoff_utc'], context['start_time_utc'])
    sections = analysis_sections('CFB', row, context)
    recent = text_of(sections, 'How they arrive')
    assert '6.7 points better' in recent and '+13.3' in recent and '5–0 in 5' in recent
    checkpoint = text_of(sections, 'The numbers to watch')
    assert '30 to 30' in checkpoint and '5 of those 5' in checkpoint and '25.0' in checkpoint


@pytest.mark.parametrize('sport,threshold,word', [('NFL',8,'points'),('CFB',8,'points'),('NBA',5,'points'),('CBB',5,'points'),('NHL',1,'goal')])
def test_close_finish_boundary_uses_the_sport_and_reports_both_wins_and_losses(sport, threshold, word):
    row, context, _ = fixture(sport)
    games = [game(sport, str(i), row['home_team'], 'Other', f'2026-10-0{i+1}T19:00Z', 12, 12-margin, True)
             for i, margin in enumerate([threshold, threshold+1, -threshold])]
    context['home_form'] = profile(games, sport, row['home_team'], context['cutoff_utc'], context['start_time_utc'])
    text = text_of(analysis_sections(sport, row, context), 'What the final margins reveal')
    assert f'2 final margins of {threshold} {word} or fewer' in text and '1–1 record' in text


def test_shared_opponent_keeps_each_score_and_date_separate_without_a_new_forecast():
    row, context, _ = fixture()
    before = copy.deepcopy((row, context))
    sections = analysis_sections('CFB', row, context)
    text = text_of(sections, 'A shared opponent: Other Team')
    assert '21–28' in text and '30–10' in text and 'Oct 6, 2026' in text
    assert 'probability' not in text and (row, context) == before


def test_recent_results_exclude_cutoff_day_future_corrupt_scores_and_identity_mismatches():
    row, context, _ = fixture()
    form = copy.deepcopy(context['home_form'])
    original = copy.deepcopy(form['recent_games'][0])
    extras = []
    for i, overrides in enumerate([
        {'start': '2026-10-10T10:00Z'}, {'start': '2026-10-12T19:00Z'},
        {'for': -1}, {'against': float('nan')}, {'for': 10.5}, {'for': True},
        {'home': 'Wrong Team'}, {'home_score': 999}, {'game_id': 'next'},
    ]):
        extras.append({**original, 'game_id': 'bad'+str(i), **overrides})
    form['recent_games'] += extras + [original]
    before = copy.deepcopy(form)
    recent = recent_results(form, 'CFB', row['home_team'], context)
    assert len(recent) == 5 and all(not str(g['game_id']).startswith('bad') for g in recent)
    assert form['recent_games'][0] == before['recent_games'][0]
    assert len(form['recent_games']) == len(before['recent_games'])


def test_outcomes_are_derived_from_scores_instead_of_unchecked_labels():
    row, context, _ = fixture()
    form = copy.deepcopy(context['away_form'])
    form['recent_games'][0]['outcome'] = 'W'
    assert recent_results(form, 'CFB', row['away_team'], context)[0]['outcome'] == 'L'


def test_meeting_window_rejects_target_future_wrong_teams_and_fractional_finals():
    row, context, _ = fixture()
    original = context['previous_meetings'][0]
    context['previous_meetings'] += [dict(original),
        dict(original, game_id='future', start='2026-10-12T19:00Z'),
        dict(original, game_id='other', home='Wrong Team'),
        dict(original, game_id='bad', home_score=20.5),
        dict(original, game_id='next')]
    meetings = checked_meetings('CFB', row, context)
    assert len(meetings) == 1 and meetings[0]['game_id'] == original['game_id']


def test_recent_reversal_is_only_called_out_when_the_margin_order_changes():
    row, context, _ = fixture()
    for side, name, margins in [('away_form',row['away_team'],[40]*5+[0]*5),('home_form',row['home_team'],[-40]*5+[10]*5)]:
        games = [game('CFB', side+str(i), name, 'Other', f'2026-09-{i+1:02}T19:00Z', 50, 50-margin, True) for i, margin in enumerate(margins)]
        context[side] = profile(games, 'CFB', name, context['cutoff_utc'], context['start_time_utc'])
    assert any(s['title'] == 'Recent form changes the conversation' for s in analysis_sections('CFB', row, context))
    games = [game('CFB', 'equal'+str(i), row['home_team'], 'Other', f'2026-09-{i+1:02}T19:00Z', 50, 50-margin, True) for i, margin in enumerate([40]*5+[0]*5)]
    context['home_form'] = profile(games, 'CFB', row['home_team'], context['cutoff_utc'], context['start_time_utc'])
    assert not any(s['title'] == 'Recent form changes the conversation' for s in analysis_sections('CFB', row, context))


def test_sparse_context_and_postgame_fields_do_not_create_extra_evidence():
    row, context, _ = fixture()
    assert analysis_sections('CFB', row, None) == []
    before = analysis_sections('CFB', row, context)
    row.update(actual_home_score=99, actual_away_score=0, correct=1, settled=True)
    assert analysis_sections('CFB', row, context) == before
    context['home_form'] = {};context['away_form'] = {};context['previous_meetings'] = []
    text = ' '.join(p for s in analysis_sections('CFB', row, context) for p in s['paragraphs'])
    assert 'unavailable' in text and 'averaging' not in text and 'Recent form' not in text


def test_comparison_and_story_share_the_same_checked_recent_sample():
    from matchup_preview_ui import comparison_rows
    row, context, _ = fixture()
    context['away_form']['recent_games'][0]['outcome'] = 'W'
    future = dict(context['away_form']['recent_games'][0], game_id='future', start='2026-10-12T19:00Z')
    context['away_form']['recent_games'].append(future)
    assert comparison_rows('CFB', context)[-1][1] == '0–1 in 1'


def test_equal_scoring_does_not_describe_one_team_as_the_higher_scoring_side():
    row, context, _ = fixture()
    context['away_form']['scored_per_game'] = context['home_form']['scored_per_game']
    text = ' '.join(p for s in analysis_sections('CFB', row, context) for p in s['paragraphs'])
    assert 'nearly level' in text and 'higher-scoring side' not in text
