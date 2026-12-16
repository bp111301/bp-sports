import unittest
import pandas as pd
from compact_board_ui import prepare_compact, date_options, compact_html
from overview_ui import FROZEN_NHL
from nba_primary import BASE_HASH, INJURY_HASH

class CompactBoardTests(unittest.TestCase):
    def test_nfl_dropdown_does_not_invent_an_off_day(self):
        now=pd.Timestamp('2026-10-14T13:00Z')
        board=pd.DataFrame({'date':['2026-10-11','2026-10-15','2026-10-18']})
        dates,default=date_options(board,now,'NFL')
        self.assertNotIn('2026-10-14',dates)
        self.assertEqual(default,'2026-10-15')
        actual_wednesday=pd.DataFrame({'date':['2026-10-14']})
        self.assertEqual(date_options(actual_wednesday,now,'NFL')[0],['2026-10-14'])
    def test_saved_probability_is_preserved_when_live_scores_change(self):
        now=pd.Timestamp('2026-10-14T02:00Z')
        record=dict(game_id='g',bundle_sha256=FROZEN_NHL,candidate='reference_control',status='pending',home_team='DET',away_team='NJD',home_win_prob=.6,created_at_utc='2026-10-12T12:00Z',start_time_utc='2026-10-14T00:00Z')
        payload={'nhl':{'ok':True,'data':[record]}}
        board,_=prepare_compact('NHL',payload,{},now)
        changed={'games':{'NHL:g':dict(sport='NHL',home_team='DET',away_team='NJD',state='live',home_score=1,away_score=5,start_time_utc='2026-10-14T00:00Z',detail='3rd')}}
        refreshed,_=prepare_compact('NHL',payload,changed,now)
        self.assertEqual(board.iloc[0].p,refreshed.iloc[0].p)
        self.assertFalse(refreshed.iloc[0].settled)
        self.assertIn('Limited data',compact_html(refreshed.iloc[0],changed,now))
        self.assertNotIn('60.0%',compact_html(refreshed.iloc[0],changed,now))
        self.assertIn('Saved pregame pick',compact_html(refreshed.iloc[0],changed,now))

    def test_nba_board_preserves_injury_adjusted_saved_forecast(self):
        now = pd.Timestamp('2026-11-09T23:30Z')
        start = '2026-11-10T00:00:00Z'
        record = dict(game_id='nba1', season=2027, season_type=2, bundle_sha256=BASE_HASH,
                      home_id='2', away_id='8', home_team='BOS', away_team='DET',
                      start_time_utc=start, created_at_utc='2026-11-09T12:00:00Z',
                      home_win_prob=.55, status='pending')
        adjustment = dict(home_id='2', away_id='8', start_time_utc=start,
                          created_at_utc='2026-11-09T23:00:00Z', candidate_probability=.47)
        payload = {
            'nba': dict(ok=True, data=dict(feed_status='enabled', bundle_sha256=BASE_HASH, predictions=[record])),
            'nba_injury': dict(ok=True, data=dict(bundle_sha256=INJURY_HASH, picks={'nba1': adjustment})),
        }
        board, available = prepare_compact('NBA', payload, {}, now)
        self.assertTrue(available['nba'])
        self.assertEqual(board.iloc[0].p, .47)
        self.assertEqual(board.iloc[0].details['nba_baseline_probability'], .55)

    def test_cbb_dates_use_central_and_reject_bad_snapshot_identity(self):
        now=pd.Timestamp('2026-10-14T00:00Z')
        record=dict(game_id='c',season=2027,season_type=2,bundle_sha256='fixed',home_team='Home',away_team='Away',home_win_prob=.7,created_at_utc='2026-10-13T23:00Z',start_time_utc='2026-11-03T00:00Z',status='pending')
        feed=dict(bundle_sha256='fixed',predictions=[record,{**record,'game_id':'bad','bundle_sha256':'different'},{**record,'game_id':'late','created_at_utc':'2026-11-03T01:00Z'}])
        board,_=prepare_compact('CBB',{}, {},now,feed)
        self.assertEqual(len(board),1)
        self.assertEqual(board.iloc[0].date,'2026-11-02')
        dates,default=date_options(board,now)
        self.assertEqual(default,'2026-11-02')
        self.assertIn('2026-10-13',dates)

    def test_final_score_does_not_claim_a_grade_before_settlement(self):
        now=pd.Timestamp('2026-10-14T02:00Z')
        record=dict(game_id='g',bundle_sha256=FROZEN_NHL,candidate='reference_control',status='pending',home_team='DET',away_team='NJD',home_win_prob=.6,created_at_utc='2026-10-12T12:00Z',start_time_utc='2026-10-14T00:00Z')
        board,_=prepare_compact('NHL',{'nhl':{'ok':True,'data':[record]}},{},now)
        output=compact_html(board.iloc[0],{},now)
        self.assertIn('Saved pregame pick',output)
        self.assertNotIn('>WIN<',output)

    def test_settled_ledger_final_overrides_stale_live_score(self):
        now=pd.Timestamp('2026-10-14T02:00Z')
        record=dict(game_id='g',bundle_sha256=FROZEN_NHL,candidate='reference_control',status='settled',home_team='DET',away_team='NJD',home_win_prob=.6,created_at_utc='2026-10-12T12:00Z',start_time_utc='2026-10-14T00:00Z',home_score=4,away_score=5,actual_home_win=0)
        stale={'games':{'NHL:g':dict(sport='NHL',home_team='DET',away_team='NJD',state='live',home_score=1,away_score=2,start_time_utc='2026-10-14T00:00Z',detail='3rd')}}
        board,_=prepare_compact('NHL',{'nhl':{'ok':True,'data':[record]}},stale,now)
        output=compact_html(board.iloc[0],stale,now)
        self.assertIn('NHL · Final',output)
        self.assertIn('<strong>5</strong>',output)
        self.assertNotIn('3rd',output)

if __name__=='__main__':unittest.main()
