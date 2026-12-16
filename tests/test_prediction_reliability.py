import copy
import unittest
from prediction_reliability import assess_nhl_prediction

class ReliabilityTests(unittest.TestCase):
    def setUp(self):
        self.row={'game_id':'2026020051','home_team':'SEA','away_team':'VGK','home_win_prob':.923646349229591}
        self.features={'pp_rate_20_diff':.01,'gf_rate_20_diff':.2}
        self.source={'source_sha256':{'snapshot':'a'*64},'bundle_sha256':'b'*64}
    def test_seattle_missing_power_play_keeps_raw_and_hides_confidence(self):
        original=copy.deepcopy(self.row)
        out=assess_nhl_prediction(self.row,{'team_features':{**self.features,'pp_rate_20_diff':None}},self.source)
        self.assertEqual(out['state'],'input_validation_failed');self.assertFalse(out['show_probability'])
        self.assertEqual(out['raw_probability'],original['home_win_prob']);self.assertEqual(self.row,original)
    def test_extreme_valid_inputs_remain_under_review(self):
        result=assess_nhl_prediction(self.row,self.features,self.source)
        self.assertEqual(result['state'],'under_review');self.assertFalse(result['show_probability'])
    def test_unknown_inputs_and_sources_never_appear_validated(self):
        self.assertEqual(assess_nhl_prediction({**self.row,'home_win_prob':.65})['state'],'limited_data')
    def test_invalid_teams_and_inputs(self):
        for row in ({**self.row,'home_team':'UNKNOWN'},{**self.row,'home_win_prob':float('nan')},{**self.row,'away_team':'SEA'}):
            self.assertEqual(assess_nhl_prediction(row,self.features,self.source)['state'],'input_validation_failed')
    def test_clean_nonextreme_and_recorded_distribution_bounds(self):
        row={**self.row,'home_win_prob':.65}
        self.assertTrue(assess_nhl_prediction(row,self.features,self.source)['show_probability'])
        out=assess_nhl_prediction(row,self.features,{**self.source,'feature_bounds':{'gf_rate_20_diff':[-.1,.1]}})
        self.assertEqual(out['state'],'under_review')
    def test_documented_incident_survives_missing_snapshot(self):
        out=assess_nhl_prediction(self.row,audit={'games':{'2026020051':{'issue':'missing_power_play_sensitivity'}}})
        self.assertEqual(out['state'],'input_validation_failed')


def test_imputed_zero_with_missing_power_play_indicator_is_not_trusted():
    from prediction_reliability import assess_nhl_prediction
    row={'game_id':'new-game','home_team':'SEA','away_team':'VGK','home_win_prob':.7}
    state=assess_nhl_prediction(row,{'pp_rate_20_diff':0,'missingindicator_pp_rate_20_diff':1},
        {'source_sha256':'source','bundle_sha256':'frozen'})
    assert not state['show_probability'] and 'missing_or_imputed_power_play_statistics' in state['reasons']
    assert row['home_win_prob']==.7


def test_invalid_optional_provenance_and_distribution_bounds_fail_safely():
    from prediction_reliability import assess_nhl_prediction
    row={'home_team':'DET','away_team':'CHI','home_win_prob':.6}
    for source in (float('nan'),{'source_sha256':'source','bundle_sha256':'frozen','feature_bounds':None},
                   {'source_sha256':'source','bundle_sha256':'frozen','feature_bounds':{'pp_rate_20_diff':None}}):
        state=assess_nhl_prediction(row,{'pp_rate_20_diff':0},source)
        assert not state['show_probability']
