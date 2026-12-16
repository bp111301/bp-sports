import copy
import hashlib
import json
import pandas as pd
from cfb_display_forecasts import build_display, project_row

START='2026-12-05T01:00Z'
ORIGINAL=dict(game_id=1,home_team='Utah',away_team='Texas Tech',home_win_prob=.38,
              snapshot_created_utc='2026-11-27T19:00Z',predicted_winner='Texas Tech')
FIXTURE=dict(game_id=1,start_date=START)

def receipt(p=.46,created='2026-12-04T23:00Z',observed='2026-12-04T23:01Z'):
 r=dict(game_id='1',home_team='Utah',away_team='Texas Tech',home_win_prob=p,
        forecast_captured_at_utc=created,observed_at_utc=observed,kickoff_utc=START,bundle_sha256='frozen')
 r['receipt_sha256']=hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
 return r

def test_latest_before_start_freezes_and_does_not_rewrite_inputs():
 records=[receipt(),receipt(.60,'2026-12-05T00:00Z','2026-12-05T00:01Z')]
 before=copy.deepcopy(records)
 display=build_display(records,[ORIGINAL],[FIXTURE],{},'2026-12-05T00:30Z','frozen')
 assert display['games']['1']['home_win_prob']==.60
 newer=receipt(.9,'2026-12-05T00:50Z','2026-12-05T00:51Z')
 assert build_display([*records,newer],[ORIGINAL],[FIXTURE],display,START,'frozen')==display
 assert records==before
 # Past games cannot receive a retroactive replacement when first migrating.
 assert not build_display(records,[ORIGINAL],[FIXTURE],{},START,'frozen')['games']

def test_late_observations_and_invalid_hashes_rejected():
 import pytest
 late=receipt(observed=START)
 assert not build_display([late],[ORIGINAL],[FIXTURE],{},START,'frozen')['games']
 bad=receipt();bad['home_win_prob']=.99
 with pytest.raises(ValueError,match='hash'):
  build_display([bad],[ORIGINAL],[FIXTURE],{},'2026-12-05T00:30Z','frozen')

def test_board_and_details_follow_changed_winner_without_mutating_original():
 display=build_display([receipt(.6)],[ORIGINAL],[FIXTURE],{},'2026-12-05T00:30Z','frozen')
 original={**ORIGINAL,'correct':1,'actual_winner':'Texas Tech'};before=copy.deepcopy(original)
 shown=project_row(original,display,'2026-12-05T00:30Z')
 assert shown['predicted_winner']=='Utah' and shown['correct']==0
 assert shown['home_win_prob']==.6 and original==before
 row=dict(game_id='1',home='Utah',away='Texas Tech',p=.38,created=pd.Timestamp(ORIGINAL['snapshot_created_utc']),details=ORIGINAL.copy())
 projected=project_row(row,display,'2026-12-05T02:00Z')
 assert projected['p']==.6 and projected['details']['home_win_prob']==.6
 # A verified earlier kickoff invalidates any later observations.
 assert project_row(row,display,'2026-12-05T02:00Z','2026-12-04T22:00Z')==row


def test_compact_card_and_analysis_use_same_closing_pick():
 from tests.test_overview_ui import fixture
 from compact_board_ui import prepare_compact, compact_html
 from matchup_details_ui import detail_payload
 now=pd.Timestamp.now(tz='UTC')
 payload=fixture(now)
 original=payload['cfb']['data'][0]
 captured=(now-pd.Timedelta(hours=36)).isoformat()
 payload['cfb_display']={'ok':True,'data':{'games':{'cfb1':dict(
  home_team=original['home_team'],away_team=original['away_team'],home_win_prob=.4,
  captured_at_utc=captured,observed_at_utc=captured,kickoff_utc=original['kickoff_utc'])}}}
 board,_=prepare_compact('CFB',payload,{},now)
 row=board.iloc[0]
 assert row.p==.4 and row.details['home_win_prob']==.4
 assert 'Pick lost' in compact_html(row,{},now)
 detail=detail_payload('CFB',row.to_dict())
 assert detail['pick']==original['away_team'] and detail['prob']==.6 and detail['result']=='Loss'
 assert payload['cfb']['data'][0]['home_win_prob']==.7


def test_hash_valid_reversal_cannot_establish_feature_ownership():
 r=receipt();r.pop('receipt_sha256')
 r['home_team'],r['away_team']=r['away_team'],r['home_team']
 r['receipt_sha256']=hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
 before=copy.deepcopy(r)
 assert build_display([r],[ORIGINAL],[FIXTURE],{},'2026-12-05T00:30Z','frozen')['games']=={}
 assert r==before
