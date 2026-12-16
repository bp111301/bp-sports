"""Started games, mismatched teams and late snapshots never earn final results."""
import importlib.util
from pathlib import Path
import pandas as pd
import hashlib,json
import pytest

spec=importlib.util.spec_from_file_location('final_checks',Path(__file__).resolve().parents[1]/'pipeline/check_finals.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
NOW=pd.Timestamp('2026-10-07T03:00Z')
P=dict(home_team='DET',away_team='OTT',created_at_utc='2026-10-06T22:00Z',start_time_utc='2026-10-06T23:00Z')
A=dict(home_team='DET',away_team='OTT',completed=True,start_time_utc='2026-10-06T23:00Z',home_score=3,away_score=2)

@pytest.fixture(autouse=True)
def clear_attempt_health():
    m.REQUEST_ERRORS.clear();m.LIFECYCLE.clear();m.CHECKED_IDS.clear();m.ACTIVE_PENDING=None

def test_only_confirmed_final_with_matching_teams_and_pregame_capture():
    assert m.final_valid(P,A,NOW)
    for changes in [dict(completed=False),dict(home_team='BUF'),dict(home_score=None),dict(home_score=-1),dict(home_score=2.5),dict(home_score=float('nan')),dict(start_time_utc='2026-10-06T21:00Z'),dict(start_time_utc='2026-10-07T04:00Z')]:
        assert not m.final_valid(P,{**A,**changes},NOW)
    assert not m.final_valid({**P,'created_at_utc':'bad'},A,NOW)
    assert not m.final_valid({**P,'created_at_utc':P['start_time_utc']},A,NOW)

def test_metrics_use_preserved_probabilities():
    rows=[dict(home_win_prob=.8,actual_home_win=1),dict(home_win_prob=.6,actual_home_win=0)]
    r=m.metrics(rows)
    assert r['games']==2 and r['correct']==1 and r['accuracy']==.5
    assert abs(r['brier']-.2)<1e-12
    assert m.metrics([])['accuracy'] is None

def test_pending_dates_accept_both_ledger_timestamp_formats():
    dates=m.pending_dates(pd.Series(['2026-10-07T00:00:00.000Z','2026-10-07 00:00:00+00:00','2026-10-08T00:00:00Z',None]),NOW)
    assert dates=={pd.Timestamp('2026-10-06').date()}

def test_nhl_grades_once_and_preserves_saved_predictions(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path)
    for folder in ['model/nhl/v2_research','model/nhl/goalie_experiment','data/nhl/v2_research','data/nhl/goalie_experiment']:
        Path(folder).mkdir(parents=True)
    sha=hashlib.sha256(b'frozen').hexdigest()
    for folder,file in [('v2_research','watchlist.joblib'),('goalie_experiment','frozen_bundle.joblib')]:
        Path(f'model/nhl/{folder}/{file}').write_bytes(b'frozen')
        Path(f'model/nhl/{folder}/manifest.json').write_text(json.dumps(dict(bundle_sha256=sha)))
        Path(f'data/nhl/{folder}/summary.json').write_text('{}')
    row={**P,'game_id':1,'candidate':'reference_control','home_win_prob':.6,'bundle_sha256':sha,'status':'pending','actual_home_win':None,'settled_at_utc':None}
    lp=Path('data/nhl/v2_research/prediction_ledger.csv');pd.DataFrame([row]).to_csv(lp,index=False)
    pair={**P,'game_id':1,'bundle_sha256':sha,'probabilities':dict(team_control=.6,inferred_goalie=.65,confirmed_goalie=.7),'status':'pending','actual_home_win':None,'settled_at_utc':None}
    pp=Path('data/nhl/goalie_experiment/paired_ledger.jsonl');pp.write_text(json.dumps(pair)+'\n')
    monkeypatch.setattr(m,'get',lambda url:dict(id=1,homeTeam=dict(abbrev='DET',score=3),awayTeam=dict(abbrev='OTT',score=2),startTimeUTC=P['start_time_utc'],gameState='FINAL'))
    m.nhl(NOW)
    graded=pd.read_csv(lp).iloc[0].to_dict();paired=json.loads(pp.read_text())
    assert graded['status']=='settled' and paired['actual_home_win']==1
    for key in ['home_win_prob','created_at_utc','start_time_utc','bundle_sha256']:assert graded[key]==row[key]
    assert paired['probabilities']==pair['probabilities']
    csv_before=lp.read_bytes();pair_before=pp.read_bytes();m.nhl(NOW+pd.Timedelta(minutes=15))
    assert lp.read_bytes()==csv_before and pp.read_bytes()==pair_before

def test_cfb_fetches_omitted_scoreboard_games_by_id(monkeypatch):
    now=pd.Timestamp('2026-10-25T13:00Z')
    pending=pd.DataFrame([
        dict(game_id=1,schedule_kickoff_utc='2026-10-24T19:30Z',kickoff_utc='2026-10-24T19:30Z'),
        dict(game_id=42,schedule_kickoff_utc='2026-10-24T23:30Z',kickoff_utc='2026-10-24T23:30Z'),
        dict(game_id=43,schedule_kickoff_utc='2026-10-26T23:30Z',kickoff_utc='2026-10-26T23:30Z'),
        dict(game_id=42,schedule_kickoff_utc='2026-10-24T23:30Z',kickoff_utc='2026-10-24T23:30Z'),
    ])
    monkeypatch.setattr(m,'espn_events',lambda sport,dates:[dict(id=str(i)) for i in range(1,26)])
    calls=[]
    def get(url):
        calls.append(url)
        return dict(header=dict(id='42',competitions=[dict(id='42',status=dict(type=dict(completed=True,state='post')))]))
    monkeypatch.setattr(m,'get',get)
    events={e['id']:e for e in m.cfb_pending_events(pending,now)}
    assert len(events)==26 and events['42']['competitions'][0]['status']['type']['completed']
    assert len(calls)==1 and calls[0].endswith('event=42')
    assert '43' not in events

def test_cfb_direct_lookup_rejects_wrong_event_identity(monkeypatch):
    import pytest
    pending=pd.DataFrame([dict(game_id=42,schedule_kickoff_utc='2026-10-24T23:30Z',kickoff_utc='2026-10-24T23:30Z')])
    monkeypatch.setattr(m,'espn_events',lambda sport,dates:[])
    for header in [dict(id='41',competitions=[dict(id='42')]),dict(id='42',competitions=[dict(id='41')]),dict(id='42',competitions=[])]:
        monkeypatch.setattr(m,'get',lambda url:dict(header=header))
        with pytest.raises(ValueError,match='identity mismatch'):
            list(m.cfb_pending_events(pending,pd.Timestamp('2026-10-25T13:00Z')))


def basketball_event(gid='42',completed=True,**changes):
    competition=dict(id=gid,date=P['start_time_utc'],neutralSite=True,timeValid=True,
                     status=dict(type=dict(name='STATUS_FINAL' if completed else 'STATUS_IN_PROGRESS',state='post' if completed else 'in',completed=completed)),
                     competitors=[dict(homeAway='home',team=dict(id='2'),score='80'),dict(homeAway='away',team=dict(id='3'),score='70')])
    competition.update(changes)
    return dict(id=gid,season=dict(year=2027,type=2),competitions=[competition])


def test_basketball_lookup_falls_back_for_omitted_games_and_ignores_future(monkeypatch):
    rows=[dict(game_id='42',start_time_utc=P['start_time_utc']),dict(game_id='43',start_time_utc='2026-10-08T23:00Z')]
    calls=[]
    def get(url):
        calls.append(url)
        return {'events':[]} if '/scoreboard?' in url else {'header':basketball_event()}
    monkeypatch.setattr(m,'get',get)
    result=m.basketball_schedule('cbb',rows,NOW)
    assert len(result)==1 and result.iloc[0].game_id=='42'
    assert len(calls)==2 and calls[1].endswith('event=42')
    assert '&groups=50' in calls[0]


def test_basketball_lookup_rejects_wrong_event_identity(monkeypatch):
    import pytest
    monkeypatch.setattr(m,'get',lambda url:{'events':[]} if '/scoreboard?' in url else {'header':basketball_event('99')})
    with pytest.raises(ValueError,match='identity mismatch'):
        m.basketball_schedule('nba',[dict(game_id='42',start_time_utc=P['start_time_utc'])],NOW)


def test_summary_missing_time_flag_needs_confirmed_final_and_exact_saved_tipoff(monkeypatch):
    pending=[dict(game_id='42',start_time_utc=P['start_time_utc'])]
    for completed,start,flag,expected in [(True,P['start_time_utc'],None,True),(False,P['start_time_utc'],None,False),
                                          (True,'2026-10-06T23:30Z',None,False),(True,P['start_time_utc'],False,False)]:
        event=basketball_event(completed=completed,date=start)
        if flag is None:event['competitions'][0].pop('timeValid')
        else:event['competitions'][0]['timeValid']=flag
        monkeypatch.setattr(m,'get',lambda url:{'events':[event]})
        assert bool(m.basketball_schedule('cbb',pending,NOW).iloc[0].time_valid)==expected


def test_nba_final_check_appends_once_without_loading_or_changing_forecasts(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path);directory=Path('data/nba/prospective');directory.mkdir(parents=True)
    model=Path('model/nba/v1');model.mkdir(parents=True)
    digest=hashlib.sha256(b'frozen').hexdigest();(model/'frozen_bundle.joblib').write_bytes(b'frozen')
    (model/'manifest.json').write_text(json.dumps(dict(bundle_sha256=digest)))
    p={**P,'game_id':'42','home_id':'2','away_id':'3','season':2027,'season_type':2,'bundle_sha256':digest,'home_win_prob':.7}
    pp=directory/'predictions.jsonl';pp.write_text(json.dumps(p)+'\n');before=pp.read_bytes()
    (directory/'results.jsonl').write_text('');(directory/'dashboard.json').write_text(json.dumps({'prediction_blocked_reason':'keep this source warning'}))
    monkeypatch.setattr(m,'get',lambda url:{'events':[basketball_event()]})
    m.nba(NOW)
    assert pp.read_bytes()==before
    result=json.loads((directory/'results.jsonl').read_text());assert result['actual_home_win']==1 and result['home_score']==80
    dashboard=json.loads((directory/'dashboard.json').read_text())
    assert dashboard['record']['games']==1 and dashboard['record']['correct']==1
    assert dashboard['prediction_blocked_reason']=='keep this source warning'
    settled=(directory/'results.jsonl').read_bytes();m.nba(NOW+pd.Timedelta(minutes=5))
    assert (directory/'results.jsonl').read_bytes()==settled and pp.read_bytes()==before


def test_cbb_fast_check_preserves_forecasts_and_existing_source_warnings(tmp_path,monkeypatch):
    from types import SimpleNamespace
    monkeypatch.chdir(tmp_path);directory=Path('data/cbb/prospective');directory.mkdir(parents=True)
    root=Path('research/cbb/results');root.mkdir(parents=True);(root/'candidate_bundle.json').write_bytes(b'frozen')
    digest=hashlib.sha256(b'frozen').hexdigest()
    p={**P,'game_id':'42','home_team_id':'2','away_team_id':'3','bundle_sha256':digest,'home_win_prob':.7,'status':'pending'}
    (directory/'prediction_ledger.json').write_text(json.dumps([p]))
    warning=dict(game_id='future',reason='result_identity_mismatch')
    original=dict(bundle_sha256=digest,predictions=[p],grading_issues=[warning],capture_blocked_reason='waiting_for_stats')
    (directory/'dashboard.json').write_text(json.dumps(original));(directory/'summary.json').write_text(json.dumps(original))
    def grade(rows,schedule,now):
        assert schedule.iloc[0].home_id=='2' and schedule.iloc[0].status_type_completed
        return [{**rows[0],'status':'settled','actual_home_win':1}],[]
    monkeypatch.setattr(m,'module',lambda path:SimpleNamespace(grade=grade,summary=lambda rows:dict(saved_games=1,settled_games=1,pending_games=0)))
    monkeypatch.setattr(m,'get',lambda url:{'events':[basketball_event()]})
    m.cbb(NOW);result=json.loads((directory/'dashboard.json').read_text())
    assert result['predictions'][0]['status']=='settled'
    assert all(result['predictions'][0][k]==v for k,v in p.items() if k!='status')
    assert result['grading_issues']==[warning] and result['capture_blocked_reason']=='waiting_for_stats'


def test_temporary_final_score_request_errors_are_retried(monkeypatch):
    response = m.requests.Response()
    response.status_code = 504
    failed = m.requests.HTTPError('gateway timeout', response=response)
    success = m.requests.Response()
    success.status_code = 200
    calls = iter([failed, m.requests.ConnectionError('reset'), success])

    def get(url, timeout):
        result = next(calls)
        if isinstance(result, Exception):
            raise result
        return result

    delays = []
    monkeypatch.setattr(m.requests, 'get', get)
    monkeypatch.setattr(m, 'sleep', delays.append)
    assert m.get_response('https://example.test/final') is success
    assert delays == [1, 2]


def test_provider_failure_preserves_other_events_and_records_error():
    def fetch(gid):
        if gid==2:raise m.requests.Timeout('provider timed out')
        return gid,{'completed':True}
    assert m.fetch_available(fetch,[1,2,3])=={1:{'completed':True},3:{'completed':True}}
    assert m.REQUEST_ERRORS[0]['event_id']=='2'


def test_csv_grading_preserves_exact_forecast_strings_and_rejects_edits(tmp_path):
    path=tmp_path/'ledger.csv'
    path.write_text('prediction_id,home_win_prob,status,actual_home_win\np1,0.9236463492295910000,pending,\n')
    before=pd.read_csv(path,float_precision='round_trip');after=before.copy()
    after.loc[0,['status','actual_home_win']]=['settled',1]
    m.write_settlements(path,before,after,['status','actual_home_win'])
    assert '0.9236463492295910000' in path.read_text()
    saved=path.read_bytes();before=pd.read_csv(path);m.write_settlements(path,before,before.copy(),['status','actual_home_win'])
    assert path.read_bytes()==saved
    changed=before.copy();changed.loc[0,'home_win_prob']=.7
    with pytest.raises(AssertionError):m.write_settlements(path,before,changed,['status','actual_home_win'])
    assert path.read_bytes()==saved


def test_main_persists_degraded_health_after_saving_valid_work(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path);monkeypatch.setattr(m.sys,'argv',['check_finals','nba'])
    def grade(now):
        m.REQUEST_ERRORS.append({'event_id':'bad','error':'timeout'})
        m.LIFECYCLE.append({'game_id':'42','state':'postponed'})
        Path('verified-result.txt').write_text('saved')
    monkeypatch.setattr(m,'nba',grade)
    with pytest.raises(SystemExit):m.main()
    status=json.loads(Path('data/nba/result_check.json').read_text())
    assert status['status']=='degraded' and status['forecasts_unchanged']
    assert status['lifecycle'][0]['state']=='postponed'
    assert Path('verified-result.txt').read_text()=='saved'


def test_main_records_failed_attempt_without_claiming_a_success(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path);path=Path('data/current/result_check.json');path.parent.mkdir(parents=True)
    path.write_text(json.dumps({'status':'success','checked_at_utc':'2026-10-06T12:00Z'}))
    monkeypatch.setattr(m.sys,'argv',['check_finals','nfl'])
    def fail(now):raise ValueError('identity changed')
    monkeypatch.setattr(m,'nfl',fail)
    with pytest.raises(ValueError,match='identity changed'):m.main()
    status=json.loads(path.read_text())
    assert status['status']=='failed' and status['checked_at_utc']=='2026-10-06T12:00Z'
    assert status['attempted_at_utc'] and 'identity changed' in status['errors'][0]['error']


def test_basketball_lifecycle_is_separate_from_saved_forecast(monkeypatch):
    pending=[dict(game_id='42',home_team_id='2',away_team_id='3',start_time_utc=P['start_time_utc'])]
    original=[r.copy() for r in pending]
    postponed=basketball_event(status=dict(type=dict(name='STATUS_POSTPONED',state='post',completed=False)))
    monkeypatch.setattr(m,'get',lambda url:{'events':[postponed]})
    schedule=m.basketball_schedule('cbb',pending,NOW)
    assert not schedule.iloc[0].status_type_completed
    assert m.LIFECYCLE[0]['state']=='postponed' and pending==original
    replaced=basketball_event(competitors=[dict(homeAway='home',team=dict(id='9'),score='80'),dict(homeAway='away',team=dict(id='3'),score='70')])
    monkeypatch.setattr(m,'get',lambda url:{'events':[replaced]})
    m.basketball_schedule('cbb',pending,NOW)
    assert m.LIFECYCLE[-1]['state']=='identity_review' and pending==original


def test_grading_does_not_advance_forecast_health(tmp_path,monkeypatch):
    # Reuse the full NBA settlement fixture, then check retained producer time.
    test_nba_final_check_appends_once_without_loading_or_changing_forecasts(tmp_path,monkeypatch)
    path=Path('data/nba/prospective/dashboard.json');dashboard=json.loads(path.read_text())
    dashboard['updated_at_utc']='2026-10-06T12:00Z';path.write_text(json.dumps(dashboard))
    m.nba(NOW+pd.Timedelta(hours=1))
    result=json.loads(path.read_text())
    assert result['updated_at_utc']=='2026-10-06T12:00Z'
    # Polling-only checks retain the last durable grading transition.
    assert result['results_checked_at_utc']==NOW.isoformat()


def test_nfl_update_grades_only_confirmed_finals_and_keeps_legacy_forecast_cells(tmp_path,monkeypatch):
    from types import SimpleNamespace
    monkeypatch.chdir(tmp_path);path=Path('data/ledger/prediction_ledger.csv');path.parent.mkdir(parents=True)
    path.write_text('prediction_id,game_id,home_team,away_team,captured_at_utc,kickoff_utc,v4_adjusted_confidence,settlement_status,actual_home_score,actual_away_score,scored_at_utc\n'
                    'p1,g1,DET,CHI,2026-10-06T18:00Z,2026-10-06T23:00Z,0.7000000000000000123,pending,,,\n')
    schedule='game_id,home_team,away_team,gameday\ng1,DET,CHI,2026-10-06\n'
    monkeypatch.setattr(m,'get_response',lambda url:SimpleNamespace(text=schedule))
    monkeypatch.setattr(m,'module',lambda path:SimpleNamespace(metrics=lambda *args:{}))
    event=dict(competitions=[dict(date='2026-10-06T23:00Z',status=dict(type=dict(state='in',completed=False)),
        competitors=[dict(homeAway='home',team=dict(abbreviation='DET'),score='24'),dict(homeAway='away',team=dict(abbreviation='CHI'),score='10')])])
    monkeypatch.setattr(m,'espn_events',lambda sport,dates:[event])
    before=path.read_bytes();m.nfl(NOW)
    assert path.read_bytes()==before
    event['competitions'][0]['status']['type']=dict(state='post',completed=True)
    m.nfl(NOW)
    assert pd.read_csv(path).iloc[0].settlement_status=='final'
    assert '0.7000000000000000123' in path.read_text()
    final=path.read_bytes();m.nfl(NOW)
    assert path.read_bytes()==final


def test_cfb_schedule_retries_malformed_download(monkeypatch):
 import gzip
 from types import SimpleNamespace
 checks=m
 calls=iter([b'upstream error',gzip.compress(b'game_id,home_team,away_team,start_date\n1,A,B,2026-12-05\n')])
 monkeypatch.setattr(checks,'get_response',lambda *a,**k:SimpleNamespace(content=next(calls)))
 monkeypatch.setattr(checks,'sleep',lambda _:None)
 assert checks.cfb_schedule('source').iloc[0].home_team=='A'


def test_100_complete_grading_polls_create_zero_git_changes(tmp_path,monkeypatch):
    import subprocess,sys
    test_nba_final_check_appends_once_without_loading_or_changing_forecasts(tmp_path,monkeypatch)
    monkeypatch.setattr(sys,'argv',['check_finals.py','nba'])
    m.main()  # establish initial durable health status
    subprocess.run(['git','init','-q'],check=True)
    subprocess.run(['git','add','.'],check=True)
    subprocess.run(['git','-c','user.name=Test','-c','user.email=test@example.invalid','commit','-qm','fixture'],check=True)
    for _ in range(100):m.main()
    assert subprocess.check_output(['git','status','--porcelain'])==b''
    assert subprocess.check_output(['git','rev-list','--count','HEAD']).strip()==b'1'
    assert len(Path('data/nba/prospective/results.jsonl').read_text().splitlines())==1


def test_100_nfl_grading_checks_leave_git_clean(tmp_path,monkeypatch):
    import subprocess
    from types import SimpleNamespace
    monkeypatch.chdir(tmp_path)
    directory=Path('data/ledger');directory.mkdir(parents=True)
    row=dict(prediction_id='nfl1',game_id='2026_01_DET_OTT',home_team='DET',away_team='OTT',captured_at_utc='2026-10-06T22:00Z',scored_at_utc='2026-10-07T03:00Z',settlement_status='final',actual_home_score=3,actual_away_score=2)
    pd.DataFrame([row]).to_csv(directory/'prediction_ledger.csv',index=False)
    monkeypatch.setattr(m,'get_response',lambda url:SimpleNamespace(text='game_id,home_team,away_team,gameday\n2026_01_DET_OTT,DET,OTT,2026-10-06\n'))
    monkeypatch.setattr(m,'espn_events',lambda sport,dates:[])
    monkeypatch.setattr(m,'module',lambda path:SimpleNamespace(metrics=lambda rows,*args:{'games':len(rows)}))
    m.nfl(NOW)
    subprocess.run(['git','init','-q'],check=True);subprocess.run(['git','add','.'],check=True)
    subprocess.run(['git','-c','user.name=Test','-c','user.email=test@example.invalid','commit','-qm','fixture'],check=True)
    for i in range(100):m.nfl(NOW+pd.Timedelta(minutes=i))
    assert subprocess.check_output(['git','status','--porcelain'])==b''
