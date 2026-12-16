import copy
import pandas as pd
from dashboard_reliability import assessment, lineage, score_correction
from compact_board_ui import compact_html
from matchup_details_ui import detail_payload


def test_nhl_known_bad_inputs_hidden_in_both_shared_views():
    r=dict(game_id='2026020051',sport='NHL',home='SEA',away='VGK',p=.9236,
           confidence=.9236,created=pd.Timestamp('2026-10-06T10:00Z'),
           start=pd.Timestamp('2026-10-07T02:00Z'),settled=True,y=0,
           details={'bundle_sha256':'d60b32b93d795cc0905f626489720640eeb4691002b40aa6b2b38440953d5cbe'})
    before=copy.deepcopy(r)
    state=assessment('NHL',r)
    assert not state['show_probability'] and state['label']=='Confidence unavailable'
    card=compact_html(pd.Series(r),{},pd.Timestamp('2026-10-08T00:00Z'))
    assert '92.4%' not in card and 'Confidence unavailable' in card and 'Pick lost' in card
    d=detail_payload('NHL',r)
    assert d['p']==.9236 and not d['reliability']['show_probability'] and r==before


def test_canonical_correction_changes_only_derived_scores():
    r=dict(game_id='401910103',sport='NBA',home='NOP',away='SAC',p=.6,settled=True,y=1,
           details=dict(home_id=3,away_id=23,home_score=120,away_score=110))
    correction=dict(sport='NBA',game_id='401910103',review_status='source_verified',
                    original_value={'3':120,'23':110},corrected_value={'3':122,'23':110},correction_id='verified1')
    before=copy.deepcopy(r)
    projected=score_correction('NBA',r,[correction])
    assert projected['home_score']==122 and projected['away_score']==110 and r==before
    correction['review_status']='identity_review'
    assert score_correction('NBA',r,[correction]) is None


def test_original_and_closing_labels_require_retained_evidence():
    r=dict(home='Utah',away='Texas Tech',start='2026-12-05T01:00Z',details={
        'display_uses_latest_pregame':True,'original_home_win_prob':.38,
        'original_snapshot_captured_at_utc':'2026-11-27T19:00Z'})
    before=copy.deepcopy(r)
    view=lineage(r,'2026-12-05T02:00Z')
    assert view['original']['pick']=='Texas Tech' and view['display_label']=='Closing saved forecast'
    assert lineage(r,'2026-12-04T00:00Z')['display_label']=='Current pregame forecast'
    assert r==before


def test_untrusted_analysis_does_not_restate_probability_in_fallback_story():
    from unittest.mock import patch
    from streamlit.testing.v1 import AppTest
    script="""
from matchup_details_ui import detail_payload,render_details
r=dict(game_id='2026020051',home_team='SEA',away_team='VGK',home_win_prob=.9236,
       created_at_utc='2026-10-06T10:00Z',start_time_utc='2026-10-07T02:00Z',
       bundle_sha256='d60b32b93d795cc0905f626489720640eeb4691002b40aa6b2b38440953d5cbe')
render_details(detail_payload('NHL',r))
"""
    with patch('matchup_details_ui.matchup_context',return_value=None),patch('game_center_ui.load_scores',return_value={}),patch('registry_status_ui.load_registry',return_value={'games':[]}):
        app=AppTest.from_string(script).run()
    assert not app.exception
    text=' '.join(str(e.value) for group in (app.markdown,app.caption,app.warning) for e in group)
    assert '92.4%' not in text and '7.6%' not in text
    assert any(m.label=='Saved confidence' and m.value=='Confidence unavailable' for m in app.metric)


def test_optional_dataframe_metadata_nan_does_not_crash_cards():
    for value in (float('nan'),None,''):
        row=dict(game_id='mixed-frame',home='Utah',away='Texas Tech',p=.6,
                 input_validation=value)
        assert assessment('CFB',row)['show_probability']
    row['input_validation']={'state':'temporarily_blocked','reasons':['unverified input ownership']}
    assert not assessment('CFB',row)['show_probability']
