import json
import unittest
from coverage_status_ui import parse_coverage, coverage_delivery, cfb_game_status, unsupported_cfb_games, COVERAGE_LIMIT

class CoverageStatusTests(unittest.TestCase):
    def fixture(self):
        return {'checked_at_utc':'2026-12-14T00:00:00Z','games':[
            {'game_id':'401874403','state':'unsupported','label':'Unsupported by current model','reasons':['Bowl outside frozen scope'], 'home_team':'A','away_team':'B','home_id':'1','away_id':'2','start_time_utc':'2026-12-15T01:00:00Z'},
            {'game_id':'1','state':'temporarily_blocked','reasons':['orientation conflict']}]}
    def test_schedule_only_cards_preserve_names_without_forecasts(self):
        report=coverage_delivery(self.fixture(),'remote_main',now='2026-12-14T01:00:00Z')
        games=unsupported_cfb_games(report,selected_date='2026-12-14')
        self.assertEqual(len(games),1);self.assertEqual(games[0]['home_team'],'A')
        self.assertNotIn('home_win_prob',games[0]);self.assertFalse(games[0]['coverage_stale'])
        self.assertEqual(unsupported_cfb_games(report,selected_date='2026-12-15'),[])
    def test_status_exposes_blocked_reasons(self):
        result=cfb_game_status(self.fixture(),1)
        self.assertEqual(result['state'],'temporarily_blocked');self.assertTrue(result['coverage_stale'])
    def test_old_or_failed_source_is_labeled(self):
        result=coverage_delivery(self.fixture(),'local_fallback','remote failed',now='2026-12-15T01:00:00Z')
        self.assertTrue(result['_delivery']['stale']);self.assertEqual(result['_delivery']['reason'],'remote failed')
    def test_bounded_parse_rejects_bad_or_duplicate_events(self):
        self.assertEqual(len(parse_coverage(json.dumps(self.fixture()).encode())['games']),2)
        for value in ({}, {'games':[{'game_id':'1','state':'invented','reasons':[]}]}, {'games':[{'game_id':'1','state':'supported','reasons':[]},{'game_id':'1.0','state':'supported','reasons':[]}]}):
            with self.assertRaises(ValueError):parse_coverage(json.dumps(value).encode())
        with self.assertRaises(ValueError):parse_coverage(b' '*(COVERAGE_LIMIT+1))
    def test_legacy_entries_cannot_invent_schedule_cards(self):
        self.assertEqual(unsupported_cfb_games({'games':[{'game_id':'1','state':'unsupported','reasons':[]}]}),[])
