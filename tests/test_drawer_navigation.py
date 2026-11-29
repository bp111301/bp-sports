"""Navigation must preserve selected sport and leave saved data untouched."""
import copy
from pathlib import Path
from unittest.mock import patch
import pytest
from streamlit.testing.v1 import AppTest
from tests.test_overview_ui import fixture,navigate_report

APP=Path(__file__).resolve().parents[1]/'app.py'

@pytest.mark.parametrize('page',['Season records','Results','Confidence','Research'])
def test_drawer_opens_one_report_and_returns_to_selected_sport(page):
    data=fixture();before=copy.deepcopy(data)
    with patch('overview_ui.load_overview',return_value=data),patch('game_center_ui.load_scores',return_value={}):
        app=AppTest.from_file(APP,default_timeout=20)
        app.session_state['bp_sport']='NBA'
        app.run()
        assert not app.exception and app.radio(key='bp_sport').options==['NFL','CFB','NHL','NBA','CBB']
        assert not app.tabs and not any(b.key=='open_NFL' for b in app.button)
        navigate_report(app,page)
        assert not app.exception and app.session_state['bp_page']==page
        assert app.radio(key='bp_sport').value=='NBA' and not app.tabs
        assert bool(app.selectbox(key='overview_confidence_sport') if page=='Confidence' else True)
        if page!='Confidence':assert not any(s.key=='overview_confidence_sport' for s in app.selectbox)
        if page!='Results':assert not any(d.key=='daily_date' for d in app.date_input)
        app.button(key='bp_back_to_board').click().run()
        assert not app.exception and app.session_state['bp_page']=='Board' and app.radio(key='bp_sport').value=='NBA'
    assert data==before

def test_old_overview_session_migrates_to_cfb_without_touching_favorites():
    with patch('overview_ui.load_overview',return_value=fixture()),patch('game_center_ui.load_scores',return_value={}):
        app=AppTest.from_file(APP,default_timeout=20)
        app.session_state['bp_sport']='Overview'
        app.query_params['teams']='NFL:DET|CFB:Texas Tech'
        app.run()
        assert not app.exception and app.radio(key='bp_sport').value=='CFB'
        assert app.multiselect(key='bp_favorites').value==['NFL:DET','CFB:Texas Tech']
        assert 'Overview' not in app.radio(key='bp_sport').options
