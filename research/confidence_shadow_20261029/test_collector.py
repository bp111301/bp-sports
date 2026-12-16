import importlib.util
from pathlib import Path
import numpy as np,pandas as pd,pytest,gzip,json
s=importlib.util.spec_from_file_location('collector',Path(__file__).with_name('collect.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m)

def history():return pd.DataFrame([dict(game_id=1,season=2026,start_date='2026-10-20',home_team_id=1,away_team_id=2,home_points=30,away_points=10,neutral_site='false'),dict(game_id=2,season=2026,start_date='2026-10-22',home_team_id=2,away_team_id=1,home_points=10,away_points=20,neutral_site='true')])
def test_single_target_strength_matches_registered_recipe_and_excludes_future():
 h=history();t=dict(game_id=3,season=2026,start_date='2026-10-25',home_team_id=1,away_team_id=2,home_points=0,away_points=0,neutral_site=False)
 value,b=m.strength_at(h,t)
 d=pd.concat([h,pd.DataFrame([t])],ignore_index=True);g=d.rename(columns={'start_date':'date','home_team_id':'home_id','away_team_id':'away_id','home_points':'home_score','away_points':'away_score'});g['home_field']=m.e.cfb.base.build_matrix(d).home_field
 expected,_=m.fit.s.strength_features(g,'cfb');assert np.isclose(value,expected.iloc[-1].strength_diff,atol=1e-12,rtol=0)
 future=pd.DataFrame([{**t,'game_id':4,'start_date':'2026-10-24','home_points':999,'away_points':0}]);future2=pd.DataFrame([{**t,'game_id':5,'start_date':'2026-10-26','home_points':999,'away_points':0}])
 assert m.strength_at(pd.concat([h,future,future2],ignore_index=True),t)[0]==value
 assert b['source_games']==2

def test_snapshot_content_address_and_no_overwrite(tmp_path,monkeypatch):
 monkeypatch.setattr(m,'OUT',tmp_path);monkeypatch.setattr(m,'ROOT',tmp_path);snapshot={'sport':'cfb','targets':[{'x':1.2345678901234567}]};digest,p=m.save_snapshot(snapshot)
 path=tmp_path/'inputs'/f'{digest}.json.gz';raw=gzip.decompress(path.read_bytes());assert json.loads(raw)==snapshot
 assert m.hashlib.sha256(raw).hexdigest()==digest
 m.save_snapshot(snapshot);path.write_bytes(gzip.compress(b'bad'))
 with pytest.raises(ValueError,match='rewrite'):m.save_snapshot(snapshot)

def test_empty_report_has_no_invented_results():
 report=m.report({},{});assert report['results']['cfb']['paired_settled_games']==0
 assert report['results']['nhl']['metrics']['reference']['overall']['games']==0
 assert not report['results']['cfb']['minimum_review_sample_reached']

def test_reference_dependency_guard():
 worker=m.module('refworker',Path(__file__).with_name('reference_worker.py'))
 with pytest.raises(ValueError,match='environment'):worker.run({'sport':'cfb'},'unused')

def test_one_sport_failure_preserves_other_sports_valid_capture(tmp_path,monkeypatch):
 monkeypatch.setattr(m,'OUT',tmp_path);t=m.now();start=t+pd.Timedelta(days=1)
 r=dict(forecast_key='isolation:cfb:1',sport='cfb',game_id=1,home_id=2,away_id=3,game_state='STATUS_SCHEDULED',captured_at_utc=t.isoformat(),input_snapshot_at_utc=t.isoformat(),start_time_utc=start.isoformat(),reference_home_win_prob=.7,challenger_home_win_prob=.6,reference_bundle_sha256='a'*64,challenger_bundle_sha256='b'*64,input_snapshot_sha256='c'*64)
 monkeypatch.setattr(m,'cfb_inputs',lambda existing:({'sport':'cfb'}, {}, {'new_targets':1}))
 def failed(existing):raise ValueError('known source delay')
 monkeypatch.setattr(m,'nhl_inputs',failed);monkeypatch.setattr(m,'forecasts',lambda *args:[r]);monkeypatch.setattr(m.sys,'argv',['collect','--reference-python','unused'])
 with pytest.raises(SystemExit):m.main()
 assert len(m.events.read_events(tmp_path/'forecasts.jsonl','forecast_key'))==1
 health=json.loads((tmp_path/'health.json').read_text());assert health['errors'][0]['sport']=='nhl' and health['sports']['cfb']['new_paired_forecasts']==1


def test_changed_start_is_logged_for_review_without_failing_collection(tmp_path, monkeypatch):
    monkeypatch.setattr(m, 'OUT', tmp_path)
    forecast = dict(forecast_key='cfb:42', sport='cfb', game_id=42, home_id=2, away_id=3,
                    start_time_utc='2026-10-24T18:00:00Z')
    m.events.append(tmp_path/'forecasts.jsonl', [forecast], 'forecast_key')
    final = dict(game_id=42, home_id=2, away_id=3, state='STATUS_FINAL',
                 start_time_utc='2026-10-24T19:00:00Z')
    monkeypatch.setattr(m, 'cfb_inputs', lambda existing: ({'sport':'cfb'}, {42:final}, {}))
    monkeypatch.setattr(m, 'forecasts', lambda *args: [])
    monkeypatch.setattr(m.sys, 'argv', ['collect', '--sport', 'cfb', '--reference-python', 'unused'])
    m.main()
    health = json.loads((tmp_path/'health.json').read_text())
    assert health['errors'] == []
    assert [r['forecast_key'] for r in health['settlement_reviews']] == ['cfb:42']
    assert m.events.read_events(tmp_path/'settlements.jsonl', 'forecast_key') == {}


def cfb_gate_fixture():
    regular=dict(game_id=100,home_team='Indiana',away_team='UCLA',home_id=84,away_id=26,
                 season_type='regular',fbs_game=True,neutral_site=True)
    bowl={**regular,'game_id':200,'season_type':'postseason','season_type_id':3}
    raw=dict(game_id=100,home_team='Indiana',away_team='UCLA',home_team_id=84,away_team_id=26,
             home_pregame_elo=1657,away_pregame_elo=2052)
    return regular,bowl,raw


def test_cfb_bowl_without_matchup_inputs_is_unsupported_and_does_not_fail():
    regular,bowl,raw=cfb_gate_fixture()
    supported,states=m.cfb_target_coverage(pd.DataFrame([regular,bowl]),pd.DataFrame([raw]))
    assert supported.game_id.tolist()==[100]
    assert next(row for row in states if row['game_id']=='200')['state']=='unsupported'
    assert m.cfb_coverage_errors(states)==[]


def test_cfb_missing_regular_inputs_still_produce_failure():
    regular,bowl,raw=cfb_gate_fixture()
    supported,states=m.cfb_target_coverage(pd.DataFrame([regular,bowl]),pd.DataFrame(columns=['game_id']))
    assert supported.empty
    errors=m.cfb_coverage_errors(states)
    assert len(errors)==1 and errors[0]['game_id']=='100'
    assert errors[0]['state']=='awaiting_required_data'


def test_cfb_identity_conflict_and_archived_neutral_reversal_quarantine():
    regular,bowl,raw=cfb_gate_fixture()
    receipt=dict(game_id=100,home_team='UCLA',away_team='Indiana',feature_vectors={'context':{'elo_diff':-1024}})
    for inputs,history in [({**raw,'home_team_id':26},[]),(raw,[receipt])]:
        supported,states=m.cfb_target_coverage(pd.DataFrame([regular]),pd.DataFrame([inputs]),history)
        assert supported.empty
        assert m.cfb_coverage_errors(states)[0]['state']=='temporarily_blocked'
    assert raw['home_pregame_elo']==1657


def test_cfb_scope_failure_preserves_existing_past_settlement(tmp_path,monkeypatch):
    monkeypatch.setattr(m,'OUT',tmp_path)
    regular,bowl,raw=cfb_gate_fixture()
    _,states=m.cfb_target_coverage(pd.DataFrame([regular,bowl]),pd.DataFrame(columns=['game_id']))
    current=m.now();start=current-pd.Timedelta(days=1)
    forecast=dict(forecast_key='saved:cfb:42',sport='cfb',game_id=42,home_id=2,away_id=3,
                  start_time_utc=start.isoformat(),captured_at_utc=(start-pd.Timedelta(days=1)).isoformat(),reference_home_win_prob=.7,challenger_home_win_prob=.6)
    m.events.append(tmp_path/'forecasts.jsonl',[forecast],'forecast_key')
    official=dict(game_id=42,home_id=2,away_id=3,home_score=21,away_score=10,
                  start_time_utc=start.isoformat(),state='STATUS_FINAL')
    monkeypatch.setattr(m,'cfb_inputs',lambda existing:({'sport':'cfb'}, {42:official}, {'coverage_errors':m.cfb_coverage_errors(states)}))
    monkeypatch.setattr(m,'forecasts',lambda *args:[])
    monkeypatch.setattr(m.sys,'argv',['collect','--sport','cfb','--reference-python','unused'])
    with pytest.raises(SystemExit):m.main()
    assert len(m.events.read_events(tmp_path/'settlements.jsonl','forecast_key'))==1
    health=json.loads((tmp_path/'health.json').read_text())
    assert health['errors'][0]['game_id']=='100'


@pytest.fixture(scope='module')
def known_identity_incident():
    registry=m.identity_quarantine.load_quarantines(m.ROOT/'data/reliability/identity_quarantines.json')
    item=registry['incidents'][0]
    with (m.ROOT/'data/confidence_shadow_20261029/forecasts.jsonl').open() as stream:
        forecast=next(json.loads(line) for line in stream if json.loads(line).get('forecast_key')==item['forecast_key'])
    official={**item['official_identity'],'source_receipt':item['source_evidence'].copy()}
    return registry,forecast,official


def test_known_historical_identity_is_quarantined_but_original_grader_still_rejects(known_identity_incident):
    registry,forecast,official=known_identity_incident
    with pytest.raises(ValueError,match='Official settlement identity mismatch'):
        m.events.settlement(forecast,official,m.now())
    review=m.identity_quarantine.match_identity_quarantine(registry,forecast,official)
    assert review['status']=='unresolved' and review['excluded_from_grading'] is True
    assert review['saved_forecast_event_sha256']==forecast['event_sha256']
    ui=m.identity_quarantine.quarantine_for_game(registry,'cfb',401869534)
    assert ui['show_probability'] is False
    assert ui['incident_id']==review['incident_id']


def test_changed_official_identity_or_forecast_remains_fatal(known_identity_incident):
    registry,forecast,official=known_identity_incident
    for changed in ({**official,'home_id':999},{**official,'away_id':999},{**official,'game_id':42},
                    {**official,'start_time_utc':'2026-12-06T02:00:00Z'},
                    {**official,'home_score':32},{**official,'neutral_site':False},
                    {**official,'competition_event_id':'42'}):
        assert m.identity_quarantine.match_identity_quarantine(registry,forecast,changed) is None
    assert m.identity_quarantine.match_identity_quarantine(registry,{**forecast,'reference_home_win_prob':.9},official) is None
    assert m.identity_quarantine.match_identity_quarantine(registry,{**forecast,'forecast_key':'new-incident'},official) is None
    assert m.identity_quarantine.match_identity_quarantine(registry,forecast,official,'Invalid settlement timing') is None


def test_current_source_evidence_required_but_article_bytes_may_change(known_identity_incident):
    registry,forecast,official=known_identity_incident
    source=official['source_receipt']
    changed={**official,'source_receipt':{**source,'sha256':'b'*64,'observed_at_utc':m.now().isoformat()}}
    assert m.identity_quarantine.match_identity_quarantine(registry,forecast,changed)
    for source in ({}, {**source,'sha256':'bad'},{**source,'url':'https://example.com'},
                   {**source,'observed_at_utc':'2020-01-01T00:00:00Z'},
                   {**source,'observed_at_utc':'2099-01-01T00:00:00Z'}):
        assert m.identity_quarantine.match_identity_quarantine(registry,forecast,{**official,'source_receipt':source}) is None


def test_corrupt_or_unsafe_quarantine_registry_fails_closed(tmp_path,known_identity_incident):
    import copy
    registry,forecast,official=known_identity_incident
    broken=copy.deepcopy(registry);broken['incidents'][0]['excluded_from_grading']=False
    path=tmp_path/'quarantines.json';path.write_text(json.dumps(broken))
    with pytest.raises(ValueError,match='integrity'):m.identity_quarantine.load_quarantines(path)
    broken.pop('registry_sha256');broken['registry_sha256']=m.identity_quarantine.digest(broken)
    with pytest.raises(ValueError,match='lifecycle'):m.identity_quarantine.validate_quarantines(broken)


def test_collector_exact_historical_quarantine_is_visible_nonfatal_and_ungraded(tmp_path,monkeypatch,known_identity_incident,capsys):
    registry,forecast,official=known_identity_incident
    monkeypatch.setattr(m,'OUT',tmp_path)
    m.events.append(tmp_path/'forecasts.jsonl',[forecast],'forecast_key')
    monkeypatch.setattr(m,'cfb_inputs',lambda existing:({'sport':'cfb'}, {401869534:official}, {}))
    monkeypatch.setattr(m,'forecasts',lambda *args:[])
    monkeypatch.setattr(m.sys,'argv',['collect','--sport','cfb','--reference-python','unused'])
    before=(tmp_path/'forecasts.jsonl').read_bytes()
    m.main()
    health=json.loads((tmp_path/'health.json').read_text())
    assert health['errors']==[] and health['unresolved_identity_quarantine_count']==1
    assert health['identity_quarantines'][0]['status']=='unresolved'
    assert '::warning::1 acknowledged historical identity quarantines' in capsys.readouterr().out
    assert m.events.read_events(tmp_path/'settlements.jsonl','forecast_key')=={}
    assert (tmp_path/'forecasts.jsonl').read_bytes()==before


def test_collector_changed_known_identity_still_fails(tmp_path,monkeypatch,known_identity_incident):
    registry,forecast,official=known_identity_incident
    monkeypatch.setattr(m,'OUT',tmp_path)
    m.events.append(tmp_path/'forecasts.jsonl',[forecast],'forecast_key')
    monkeypatch.setattr(m,'cfb_inputs',lambda existing:({'sport':'cfb'}, {401869534:{**official,'home_id':999}}, {}))
    monkeypatch.setattr(m,'forecasts',lambda *args:[])
    monkeypatch.setattr(m.sys,'argv',['collect','--sport','cfb','--reference-python','unused'])
    with pytest.raises(SystemExit):m.main()
    health=json.loads((tmp_path/'health.json').read_text())
    assert len(health['errors'])==1 and health['unresolved_identity_quarantine_count']==0
    assert m.events.read_events(tmp_path/'settlements.jsonl','forecast_key')=={}


def test_identity_quarantine_source_article_refresh_does_not_rewrite_health(tmp_path):
    health={'identity_quarantines':[{'incident_id':'known','official_identity_sha256':'a'*64,
                                   'current_source_receipt':{'sha256':'b'*64,'observed_at_utc':'2026-12-16T02:40:00Z'}}],
            'unresolved_identity_quarantine_count':1}
    m.persist_reports(tmp_path,{'results':{}},health)
    before=(tmp_path/'health.json').read_bytes()
    health['identity_quarantines'][0]['current_source_receipt']['sha256']='c'*64
    m.persist_reports(tmp_path,{'results':{}},health)
    assert (tmp_path/'health.json').read_bytes()==before
