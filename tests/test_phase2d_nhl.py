from copy import deepcopy
from datetime import datetime,timedelta,timezone
import hashlib,json
import numpy as np
import pandas as pd
import pytest
from research.phase2d_20261217 import nhl_live as strict
from research.phase2d_20261217 import nhl_compatible as compat
from research.phase2d_20261217.nhl_guarded import guarded_live_features
from research.phase2c_20261217.nhl_research import extract_shots as archived_extract,pregame_features


def game(gid=2026020001,date='2026-10-01',home=6,away=19,final=True):
    plays=[]
    for i,(owner,kind,x,y) in enumerate([(home,'faceoff',0,0),(home,'shot-on-goal',70,8),(home,'goal',80,4),(away,'missed-shot',-60,10)]):
        plays.append({'eventId':i+1,'sortOrder':i+1,'typeDescKey':kind,'timeInPeriod':f'00:{i*2:02d}','periodDescriptor':{'number':1,'periodType':'REG'},'homeTeamDefendingSide':'left','situationCode':'1551','details':{'eventOwnerTeamId':owner,'xCoord':x,'yCoord':y,'shotType':'wrist'}})
    return {'id':gid,'season':20262027,'gameType':2,'gameState':'OFF' if final else 'FUT','gameScheduleState':'OK','neutralSite':False,'startTimeUTC':date+'T00:00:00Z','homeTeam':{'id':home,'score':2,'abbrev':'BOS' if home==6 else 'UTA'},'awayTeam':{'id':away,'score':1,'abbrev':'STL'},'plays':plays}


def test_current_identity_is_distinct_not_a_historical_alias():
    g=game(home=68)
    with pytest.raises(strict.Blocked):strict.ordered_ids(g)
    assert compat.ordered_ids(g)==(68,19)
    g['season']=20242025
    with pytest.raises(compat.Blocked):compat.ordered_ids(g)
    g['homeTeam']['id']=59;assert compat.ordered_ids(g)==(59,19)
    g['season']=20262027
    with pytest.raises(compat.Blocked):compat.ordered_ids(g)
    g['homeTeam']['id']=999
    with pytest.raises(compat.Blocked):compat.ordered_ids(g)


def test_compatible_extractor_is_exact_for_archived_identity():
    g=game();g['season']=20242025
    a,e=archived_extract(g);b,f=compat.extract_shots(g)
    assert a==b and e==f


def test_outcome_only_fields_never_become_shot_inputs():
    g=game();a=compat.extract_shots(g)[0];g['plays'][2]['details'].update(scoringPlayerTotal=900,homeScore=99,awayScore=0,goalieInNetId=999999)
    b=compat.extract_shots(g)[0]
    assert [{k:r[k] for k in compat.SHOTCOLS} for r in a]==[{k:r[k] for k in compat.SHOTCOLS} for r in b]


def test_missing_coordinates_and_manpower_block_live_aggregation():
    g=game();bad=deepcopy(g);bad['plays'][1]['details'].pop('xCoord')
    with pytest.raises(compat.Blocked,match='required shot data missing'):compat.validate_completed_pbp(bad,g)
    bad=deepcopy(g);bad['plays'][1].pop('situationCode')
    with pytest.raises(compat.Blocked,match='required shot data missing'):compat.validate_completed_pbp(bad,g)


def test_missing_context_and_partial_api_fail_explicitly():
    g=game();bad=deepcopy(g);bad['plays'][1].pop('timeInPeriod')
    with pytest.raises(compat.Blocked):compat.validate_completed_pbp(bad,g)
    bad=deepcopy(g);bad['plays']=[]
    with pytest.raises(compat.Blocked,match='missing/partial'):compat.validate_completed_pbp(bad,g)


def test_duplicate_event_and_changed_opponent_block():
    g=game();bad=deepcopy(g);bad['plays'].append(deepcopy(bad['plays'][1]))
    with pytest.raises(compat.Blocked,match='Duplicate'):compat.validate_completed_pbp(bad,g)
    bad=deepcopy(g);bad['awayTeam']['id']=28
    with pytest.raises(compat.Blocked,match='identity mismatch'):compat.validate_completed_pbp(bad,g)


def test_target_cutoff_postponement_and_schedule_revision():
    g=game(date='2026-10-14',final=False);created='2026-10-13T20:00:00Z'
    assert compat.validate_target(g,created).isoformat()=='2026-10-13T23:00:00+00:00'
    with pytest.raises(compat.Blocked,match='after T-minus60'):compat.validate_target(g,'2026-10-13T23:01:00Z')
    bad=deepcopy(g);bad['gameScheduleState']='PPD'
    with pytest.raises(compat.Blocked,match='postponed'):compat.validate_target(bad,created)
    bad=deepcopy(g);bad['startTimeUTC']='2026-10-14T01:00:00Z'
    with pytest.raises(compat.Blocked,match='changed opponent/start'):compat.validate_target(bad,created,pinned=g)


def test_known_first_context_defaults_and_unknown_goalie_are_not_fabricated_starters():
    g=game();rows=compat.validate_completed_pbp(g,g)[0];assert rows[0]['previous_dt']==2
    one=deepcopy(g);one['plays']=one['plays'][1:];rows=compat.validate_completed_pbp(one,one)[0]
    assert rows[0]['previous_dt']==30 and rows[0]['previous_distance']==100
    assert all('goalie' not in k for k in compat.FEATURES)


def test_unexpected_nonfinite_geometry_and_model_values_reject():
    g=game();bad=deepcopy(g);bad['plays'][1]['details']['xCoord']=float('inf')
    with pytest.raises(compat.Blocked):compat.validate_completed_pbp(bad,g)
    b=json.loads((compat.FROZEN/'shot_quality_bundle.json').read_text());frame=pd.DataFrame([{k:0. for k in compat.FEATURES}]);frame.loc[0,'sq_diff']=float('inf')
    with pytest.raises(compat.Blocked,match='infinite'):compat.frozen_game_probability(b,frame)


def test_chronology_matches_original_and_target_outcome_has_no_own_effect():
    games=[];shotrows=[];scores=[];sq={}
    for i,date in enumerate(['2024-10-22','2024-10-23','2024-10-24','2024-10-25']):
        g=game(gid=i+1,date=date);g['season']=20242025;g['_goalies']={6:[10,1],19:[10,2]};games.append(g)
        s=compat.extract_shots(g)[0];p=compat.frozen_shot_probability(s);shotrows.extend(s);scores.extend(p)
        for t in [6,19]:sq[(g['id'],t)]=sum(p[j] for j,x in enumerate(s) if x['team_id']==t)
    new=compat.chronological_features(games,sq);old=pregame_features(games,shotrows,scores)
    assert np.allclose(new[compat.FEATURES],old[compat.FEATURES],equal_nan=True,rtol=0,atol=1e-12)
    changed=deepcopy(games);changed[-1]['homeTeam']['score']=99
    again=compat.chronological_features(changed,sq)
    assert np.allclose(new[compat.FEATURES],again[compat.FEATURES],equal_nan=True)


def fixtures(tmp_path):
    allgames=[game(2026020000+i+1,(datetime(2026,10,1)+timedelta(days=i)).date().isoformat()) for i in range(12)]
    target=game(2026020014,'2026-10-14',final=False);allgames.append(target);payloads=[]
    for offset in [0,7]:
        week=[]
        for i in range(7):
            date=(datetime(2026,10,1)+timedelta(days=offset+i)).date().isoformat();week.append({'date':date,'games':[g for g in allgames if g['startTimeUTC'][:10]==date]})
        payloads.append({'regularSeasonStartDate':'2026-10-01','gameWeek':week,'numberOfGames':sum(len(d['games']) for d in week)})
    snapshot=compat.snapshot_schedule(payloads);ids=set(sum(compat.eligible_history_ids(snapshot,target).values(),[]));pbps={g['id']:g for g in allgames if g['id'] in ids};receipts=[]
    for i,p in enumerate(payloads+list(pbps.values())):
        path=tmp_path/(str(i)+'.json');raw=json.dumps(p).encode();path.write_bytes(raw);url='https://api-web.nhle.com/v1/schedule/'+str(i) if 'gameWeek' in p else f"https://api-web.nhle.com/v1/gamecenter/{p['id']}/play-by-play"
        receipts.append({'path':str(path),'sha256':hashlib.sha256(raw).hexdigest(),'source_url':url,'first_observed_time':'2026-10-13T19:00:00Z','acquisition_time':'2026-10-13T19:00:00Z','publication_time':None})
    return snapshot,pbps,target,receipts


def test_raw_bound_inference_and_full_previous_day_embargo(tmp_path):
    snap,pbps,target,receipts=fixtures(tmp_path);frame,ctx=guarded_live_features(snap,pbps,target,receipts,'2026-10-13T20:00:00Z')
    assert frame.iloc[0].source_max_date_home=='2026-10-12'
    assert ctx['raw_binding']['source_payload_binding_passed']
    # No target PBP or target goalie was requested.
    assert target['id'] not in pbps and len(ctx['history_game_ids']['6'])==5


def test_mutated_pbp_or_schedule_cannot_pass_by_hashing_some_other_file(tmp_path):
    snap,pbps,target,receipts=fixtures(tmp_path);bad=deepcopy(pbps);gid=next(iter(bad));bad[gid]['plays'][1]['details']['xCoord']=10
    with pytest.raises(compat.Blocked,match='not bound'):guarded_live_features(snap,bad,target,receipts,'2026-10-13T20:00:00Z')
    badsnap=deepcopy(snap);badsnap['games'][0]['homeTeam']['score']=4
    with pytest.raises(compat.Blocked,match='not bound'):guarded_live_features(badsnap,pbps,target,receipts,'2026-10-13T20:00:00Z')


def test_missing_prior_games_and_calendar_gaps_block(tmp_path):
    snap,pbps,target,receipts=fixtures(tmp_path);pbps.pop(next(iter(pbps)))
    with pytest.raises(compat.Blocked,match='PBP missing'):guarded_live_features(snap,pbps,target,receipts,'2026-10-13T20:00:00Z')
    bad=deepcopy(snap);bad['calendar_dates'].remove('2026-10-01')
    with pytest.raises(compat.Blocked,match='missing full'):compat.eligible_history_ids(bad,target)


def test_stale_future_source_and_payload_tamper_block(tmp_path):
    snap,pbps,target,receipts=fixtures(tmp_path);r=deepcopy(receipts);r[0]['acquisition_time']='2026-10-11T19:00:00Z'
    with pytest.raises(compat.Blocked,match='stale'):guarded_live_features(snap,pbps,target,r,'2026-10-13T20:00:00Z')
    r=deepcopy(receipts);r[0]['first_observed_time']='2026-10-13T21:00:00Z'
    with pytest.raises(compat.Blocked,match='not known'):guarded_live_features(snap,pbps,target,r,'2026-10-13T20:00:00Z')
    Path=__import__('pathlib').Path;Path(receipts[0]['path']).write_text('{}')
    with pytest.raises(compat.Blocked,match='hash mismatch'):guarded_live_features(snap,pbps,target,receipts,'2026-10-13T20:00:00Z')


def test_malformed_context_clock_schema_is_blocked():
    from research.phase2d_20261217.nhl_guarded import validate_event_context_schema
    g=game();g['plays'][1]['timeInPeriod']='99:99'
    with pytest.raises(compat.Blocked,match='context clock'):validate_event_context_schema(g)


def test_overlapping_catalogue_metadata_does_not_erase_actual_target_receipt(tmp_path):
    snap,pbps,target,receipts=fixtures(tmp_path)
    payloads=[json.loads(__import__('pathlib').Path(r['path']).read_text()) for r in receipts if '/schedule/' in r['source_url']]
    later=deepcopy(payloads[-1])
    for d in later['gameWeek']:
        for g in d['games']:
            if g['id']==target['id']:g['tvBroadcasts']=[{'network':'later display metadata'}]
    path=tmp_path/'later.json';raw=json.dumps(later).encode();path.write_bytes(raw)
    receipt=dict(receipts[1],path=str(path),sha256=hashlib.sha256(raw).hexdigest())
    receipts.append(receipt);snap=compat.snapshot_schedule(payloads+[later])
    frame,_=guarded_live_features(snap,pbps,target,receipts,'2026-10-13T20:00:00Z')
    assert len(frame)==1
