import copy
import hashlib
import json
from pathlib import Path
import unittest
from collect_live import observation,append_observation,available_at,goalie_id,schedule_games,source_rows,timestamp,schedule_time_reconciliation

class CaptureSafety(unittest.TestCase):
    def test_blocked_optional_source_records_health_without_observations(self):
        import tempfile
        from unittest.mock import patch
        from types import SimpleNamespace
        import requests
        import collect_live as live
        response=requests.Response();response.status_code=403
        denied=requests.HTTPError('Forbidden',response=response)
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(live,'OUT',Path(temp)), patch.object(live,'request',return_value=SimpleNamespace(content=b'schedule',json=lambda:{})), patch.object(live,'schedule_games',return_value=[{'game_date':'2026-12-04'}]), patch.object(live,'source_page',side_effect=denied):
                live.main()
            summary=json.loads(Path(temp,'summary.json').read_text())
            self.assertEqual(summary['source_status'],'blocked')
            self.assertEqual(summary['new_observations'],0)
            self.assertEqual(summary['errors'],[])
            self.assertEqual(summary['warnings'][0]['warning'],'optional_goalie_source_blocked')

    def test_transient_source_error_retries(self):
        from unittest.mock import patch
        import requests
        import collect_live as live
        with patch.object(live,'request',side_effect=[requests.Timeout(), 'page']) as request, patch.object(live.time,'sleep'):
            self.assertEqual(live.source_page('url'),'page')
            self.assertEqual(request.call_count,2)

    def setUp(self):
        self.game={'game_id':2026020044,'game_date':'2026-10-06','start_time_utc':'2026-10-06T23:00:00Z','home_team':'TOR','away_team':'NSH'}
        self.side={'goalie_name':'Anthony Stolarz','source_goalie_id':123,'status':'Confirmed','source_reported_at_utc':'2026-10-06T15:00:00Z','report_source_name':'Reporter','report_source_url':'https://example.com/report'}
        self.source={**self.game,'home':self.side,'away':self.side.copy()}
        self.roster=[{'id':8476932,'name':'Anthony Stolarz'}]
    def record(self,source=None,when='2026-10-06T17:00:00Z',roster=None):
        return observation(self.game,source or self.source,'home',self.roster if roster is None else roster,timestamp(when),'https://example.com/board','response','snapshot')
    def test_explicit_confirmation_only(self):
        self.assertTrue(self.record()['confirmed_eligible'])
        for status in ['Likely','Unconfirmed','Expected','confirmed',None]:
            source=copy.deepcopy(self.source);source['home']['status']=status
            self.assertFalse(self.record(source)['confirmed_eligible'])
    def test_post_start_rejected_even_with_old_report_timestamp(self):
        for when in ['2026-10-06T23:00:00Z','2026-10-07T00:00:00Z']:
            with self.assertRaises(ValueError):self.record(when=when)
    def test_future_missing_and_naive_report_times_not_eligible(self):
        for when in ['2026-10-06T18:00:00Z','2026-10-06T15:00:00',None,'invalid']:
            source=copy.deepcopy(self.source);source['home']['source_reported_at_utc']=when
            self.assertFalse(self.record(source)['confirmed_eligible'])
    def test_wrong_matchup_or_start_rejected(self):
        for field,value in [('home_team','BUF'),('game_date','2026-10-05'),('start_time_utc','2026-10-06T21:00:00Z')]:
            source=copy.deepcopy(self.source);source[field]=value
            with self.assertRaises(ValueError):self.record(source)
    def test_ambiguous_and_unresolved_names_not_eligible(self):
        self.assertFalse(self.record(roster=[])['confirmed_eligible'])
        self.assertFalse(self.record(roster=self.roster+[{'id':999,'name':'Anthony Stolarz'}])['confirmed_eligible'])
        self.assertEqual(goalie_id('Lukas Dostal',[{'id':42,'name':'Lukáš Dostál'}]),42)
    def test_duplicate_poll_and_status_changes_preserve_original(self):
        rows=[];first=self.record();self.assertTrue(append_observation(rows,first))
        self.assertFalse(append_observation(rows,self.record(when='2026-10-06T17:30:00Z')))
        source=copy.deepcopy(self.source);source['home']['status']='Likely'
        self.assertTrue(append_observation(rows,self.record(source,when='2026-10-06T18:00:00Z')))
        self.assertIsNone(available_at(rows,self.game['game_id'],'home',timestamp('2026-10-06T18:30:00Z')))
        self.assertTrue(append_observation(rows,self.record(when='2026-10-06T19:00:00Z')))
        self.assertEqual(rows[0],first);self.assertEqual(len(rows),3)
    def test_publication_does_not_backdate_availability(self):
        rows=[self.record()]
        self.assertIsNone(available_at(rows,self.game['game_id'],'home',timestamp('2026-10-06T16:00:00Z')))
        self.assertIsNotNone(available_at(rows,self.game['game_id'],'home',timestamp('2026-10-06T17:01:00Z')))
        self.assertIsNone(available_at(rows,self.game['game_id'],'home',timestamp('2026-10-06T23:00:00Z')))
    def test_schedule_ignores_started_games_playoffs_and_wrong_season(self):
        g={'id':1,'season':20262027,'gameType':2,'startTimeUTC':'2026-10-06T23:00:00Z','gameState':'FUT','homeTeam':{'id':10,'abbrev':'TOR'},'awayTeam':{'id':18,'abbrev':'NSH'}}
        payload={'gameWeek':[{'date':'2026-10-06','games':[g,{**g,'id':2,'gameState':'LIVE'},{**g,'id':3,'gameType':3},{**g,'id':4,'season':20252026}]}]}
        self.assertEqual(len(schedule_games(payload,timestamp('2026-10-06T17:00:00Z'))),1)
        self.assertEqual(schedule_games(payload,timestamp('2026-10-06T23:00:00Z')),[])
    def test_wrong_source_date_fails_closed(self):
        with self.assertRaises(ValueError):source_rows({'date':'2026-10-05','data':[]},'2026-10-06')
    def fallback_fixture(self):
        game={**self.game,'game_date':'2026-11-01','start_time_utc':'2026-11-01T18:00:00Z'}
        source={**copy.deepcopy(self.source),**game,'start_time_utc':'2026-11-01T19:00:00Z'}
        source['home']['source_reported_at_utc']='2026-11-01T15:00:00Z'
        return game,source
    def test_fallback_uses_official_start_and_preserves_source_time(self):
        game,source=self.fallback_fixture();original=copy.deepcopy(source)
        row=observation(game,source,'home',self.roster,timestamp('2026-11-01T17:00:00Z'),'url','response','snapshot')
        self.assertTrue(row['confirmed_eligible'])
        self.assertEqual(row['start_time_utc'],game['start_time_utc'])
        self.assertEqual(row['source_start_time_utc'],source['start_time_utc'])
        self.assertIn('nhl_time_used',row['schedule_time_reconciliation'])
        self.assertEqual(source,original)
        self.assertIsNone(available_at([row],game['game_id'],'home',timestamp('2026-11-01T18:00:00Z')))
    def test_fallback_never_extends_pregame_window(self):
        game,source=self.fallback_fixture()
        for when in ['2026-11-01T18:00:00Z','2026-11-01T18:30:00Z']:
            with self.assertRaisesRegex(ValueError,'Post-start'):
                observation(game,source,'home',self.roster,timestamp(when),'url','response','snapshot')
    def test_fallback_does_not_relax_confirmation_requirements(self):
        game,source=self.fallback_fixture()
        for report in [None,'2026-11-01T18:30:00Z','2026-11-01T15:00:00']:
            source['home']['source_reported_at_utc']=report
            row=observation(game,source,'home',self.roster,timestamp('2026-11-01T17:00:00Z'),'url','response','snapshot')
            self.assertFalse(row['confirmed_eligible'])
    def test_other_clock_and_identity_mismatches_still_fail(self):
        game,source=self.fallback_fixture()
        for field,value in [('start_time_utc','2026-11-01T16:00:00Z'),('start_time_utc','2026-11-01T20:00:00Z'),('home_team','BUF'),('away_team','BOS'),('game_date','2026-11-02')]:
            bad={**source,field:value}
            with self.assertRaisesRegex(ValueError,'mismatch'):schedule_time_reconciliation(game,bad)
        for date in ['2026-10-30','2026-11-02','2026-03-08']:
            g={**game,'game_date':date,'start_time_utc':date+'T18:00:00Z'}
            s={**source,'game_date':date,'start_time_utc':date+'T20:00:00Z'}
            with self.assertRaisesRegex(ValueError,'mismatch'):schedule_time_reconciliation(g,s)
    def test_clock_reconciliation_covers_both_directions_and_transition_dates(self):
        for day in ['2026-10-31','2026-11-01','2026-11-02','2026-11-03','2027-11-06','2027-11-07']:
            for hour,direction in [(17,'early'),(19,'late')]:
                with self.subTest(day=day,direction=direction):
                    game={**self.game,'game_date':day,'start_time_utc':day+'T18:00:00Z'}
                    source={**self.source,**game,'start_time_utc':day+f'T{hour}:00:00Z'}
                    self.assertIn(direction,schedule_time_reconciliation(game,source))
    def test_calgary_colorado_regression_uses_official_start_after_early_source_time(self):
        game={**self.game,'game_id':2026020226,'game_date':'2026-10-31',
              'home_team':'COL','away_team':'CGY','start_time_utc':'2026-11-01T02:00:00Z'}
        source={**copy.deepcopy(self.source),**game,'start_time_utc':'2026-11-01T01:00:00Z'}
        source['home']['source_reported_at_utc']='2026-11-01T00:30:00Z'
        original=copy.deepcopy(source)
        row=observation(game,source,'home',self.roster,timestamp('2026-11-01T01:07:00Z'),'url','response','snapshot')
        self.assertTrue(row['confirmed_eligible'])
        self.assertEqual(row['start_time_utc'],game['start_time_utc'])
        self.assertEqual(row['source_start_time_utc'],source['start_time_utc'])
        self.assertIn('early',row['schedule_time_reconciliation'])
        self.assertEqual(source,original)
        self.assertIsNone(available_at([row],game['game_id'],'home',timestamp('2026-11-01T01:06:00Z')))
        for when in ['2026-11-01T02:00:00Z','2026-11-01T02:01:00Z']:
            with self.assertRaisesRegex(ValueError,'Post-start'):
                observation(game,source,'home',self.roster,timestamp(when),'url','response','snapshot')
        source['home']['source_reported_at_utc']='2026-11-01T01:30:00Z'
        row=observation(game,source,'home',self.roster,timestamp('2026-11-01T01:07:00Z'),'url','response','snapshot')
        self.assertFalse(row['confirmed_eligible'])
    def test_exact_time_after_source_correction_needs_no_exception(self):
        game,source=self.fallback_fixture();source['start_time_utc']=game['start_time_utc']
        self.assertIsNone(schedule_time_reconciliation(game,source))
    def test_live_adapter_preserves_frozen_experiment_code_identity(self):
        root=Path(__file__).resolve().parents[3]
        manifest=json.loads((root/'model/nhl/goalie_experiment/manifest.json').read_text())
        for path,expected in manifest['code_sha256'].items():
            with self.subTest(path=path):
                self.assertEqual(hashlib.sha256((root/path).read_bytes()).hexdigest(),expected)

if __name__=='__main__':unittest.main()
