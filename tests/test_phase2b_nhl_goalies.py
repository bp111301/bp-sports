from research.phase2b_20261216.nhl.goalie_profiles import asof_goalie_profile

def proof():return dict(evidence_type='pregame_starter_announcement',identity_validated=True,goalie_id=7,team_id=55,target_game_id=2,source_url='https://example.test/independent-pregame',payload_sha256='a'*64,publication_time='2024-01-03T12:00:00Z',first_observed_time='2024-01-03T12:05:00Z')
def rows():return [dict(game_id=1,goalie_id=7,event_start_utc='2024-01-01T20:00:00Z',shots_against=30,goals_against=3),dict(game_id=2,goalie_id=7,event_start_utc='2024-01-03T20:00:00Z',shots_against=30,goals_against=30)]
def call(r=None,**kw):return asof_goalie_profile(rows() if r is None else r,cutoff='2024-01-03T18:00:00Z',scenario='confirmed',goalie_id=7,team_id=55,target_game_id=2,announcement=kw.get('announcement',proof()))
def test_unknown_starter_never_inferred():assert not asof_goalie_profile(rows(),cutoff='2024-01-03T18:00:00Z')['eligible']
def test_postcut_or_postgame_proof_blocks():
 a=proof();a['first_observed_time']='2024-01-03T19:00:00Z';assert not call(announcement=a)['eligible']
 a=proof();a['evidence_type']='postgame_boxscore';assert not call(announcement=a)['eligible']
def test_missing_goalie_identity_blocks():
 a=proof();a['goalie_id']=None;assert not call(announcement=a)['eligible']
def test_target_statistics_cannot_influence_own_profile():
 a=call();r=rows();r[1]['goals_against']=0;assert call(r)==a and a['weighted_save_percentage']==.9 and a['rest_days'] is None

def test_date_only_history_not_promoted_to_precise_clock():
 r=rows();r[0]['event_start_utc']='2024-01-01';assert not call(r)['eligible']
