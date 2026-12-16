import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
import pandas as pd
from research.cfb.input_validation import classify_coverage, validate_identity, filter_inputs, load_receipts

class CfbInputTests(unittest.TestCase):
    def setUp(self):
        self.schedule={'game_id':401869534,'home_team':'Indiana','away_team':'UCLA','home_id':84,'away_id':26,'fbs_game':True,'season_type':'regular','neutral_site':True}
        self.raw={'game_id':401869534,'home_team':'Indiana','away_team':'UCLA','home_team_id':84,'away_team_id':26,'home_pregame_elo':1657,'away_pregame_elo':2052}
    def test_indiana_ucla_archived_feature_orientation_is_quarantined(self):
        receipt={'game_id':'401869534','home_team':'UCLA','away_team':'Indiana','feature_vectors':{'context':{'elo_diff':-1024.}}}
        before=copy.deepcopy(self.raw)
        out=classify_coverage(self.schedule,self.raw,receipts=[receipt])
        self.assertEqual(out['state'],'temporarily_blocked');self.assertIn('elo_sign_retained_after_team_reversal',out['reasons'])
        self.assertEqual(self.raw,before)
    def test_seven_bowls_are_explicitly_unsupported(self):
        for gid in [401874403,401874404,401874405,401874406,401874407,401874408,401932016]:
            out=classify_coverage({**self.schedule,'game_id':gid,'season_type':'postseason','season_type_id':3})
            self.assertEqual(out['state'],'unsupported')
    def test_all_five_states(self):
        self.assertEqual(classify_coverage(self.schedule)['state'],'awaiting_required_data')
        self.assertEqual(classify_coverage(self.schedule,self.raw)['state'],'supported')
        self.assertEqual(classify_coverage(self.schedule,self.raw,{**self.raw,'home_win_prob':.65})['state'],'prediction_available')
        self.assertEqual(classify_coverage(self.schedule,{**self.raw,'home_team_id':26})['state'],'temporarily_blocked')
    def test_reverse_unknown_opponent_and_event_fail_closed(self):
        for raw in ({**self.raw,'home_team':'UCLA','away_team':'Indiana'},{**self.raw,'game_id':9},{**self.raw,'away_team':'Unknown'},{**self.raw,'home_team_id':None}):
            self.assertTrue(validate_identity(raw,self.schedule))
    def test_filter_does_not_mutate_and_duplicates_rejected(self):
        raw=pd.DataFrame([self.raw]);before=raw.copy(deep=True)
        filtered,states=filter_inputs(raw,pd.DataFrame([self.schedule]))
        self.assertEqual(len(filtered),1);pd.testing.assert_frame_equal(raw,before)
        with self.assertRaises(ValueError):filter_inputs(pd.concat([raw,raw]),pd.DataFrame([self.schedule]))
    def test_archived_receipts_require_hash_integrity(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'receipts.jsonl';row={'game_id':'1'}
            row['receipt_sha256']=hashlib.sha256(json.dumps(row,sort_keys=True,separators=(',',':')).encode()).hexdigest()
            path.write_text(json.dumps(row)+'\n');self.assertEqual(len(load_receipts(path)),1)
            row['game_id']='2';path.write_text(json.dumps(row)+'\n')
            with self.assertRaises(ValueError):load_receipts(path)
