"""The live API may cap a page even when its requested limit means all rows."""
import importlib.util
import json
from pathlib import Path
from urllib.parse import parse_qs,urlparse

import pytest

spec=importlib.util.spec_from_file_location('nhl_stats',Path(__file__).with_name('nhl_stats.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


def test_server_capped_pages_are_complete_and_all_receipts_are_retained():
    rows=[{'gameId':i//2,'teamId':i%2} for i in range(716)];calls=[]
    def fetch(url):
        q=parse_qs(urlparse(url).query);start=int(q['start'][0]);calls.append(start)
        assert json.loads(q['sort'][0])==[{'property':'gameId','direction':'ASC'},{'property':'teamId','direction':'ASC'}]
        # Simulate a provider page cap smaller than the requested page size.
        return json.dumps({'data':rows[start:start+73],'total':len(rows)}),{'url':url,'sha256':str(start)}
    frame,receipts=m.report_rows('summary',fetch)
    assert frame.to_dict('records')==rows and len(receipts)==10
    assert calls==list(range(0,716,73))
    assert [r['sha256'] for r in receipts]==list(map(str,calls))


@pytest.mark.parametrize('mode',['duplicate','empty','changing_total','invalid_total','excess'])
def test_incomplete_or_unstable_sources_never_reach_forecasting(mode):
    def fetch(url):
        start=int(parse_qs(urlparse(url).query)['start'][0]);total=3
        page=[dict(gameId=1,teamId=1)]
        if start:
            page=[dict(gameId=2,teamId=2)]
            if mode=='duplicate':page=[dict(gameId=1,teamId=1)]
            elif mode=='empty':page=[]
            elif mode=='changing_total':total=4
            elif mode=='invalid_total':total='3'
            elif mode=='excess':page=[dict(gameId=i,teamId=i) for i in range(2,6)]
        return json.dumps(dict(data=page,total=total)),{}
    with pytest.raises(ValueError):m.report_rows('powerplay',fetch)


def test_empty_report_terminates_without_requesting_another_page():
    calls=[]
    def fetch(url):calls.append(url);return json.dumps(dict(total=0,data=[])),{'url':url}
    frame,receipts=m.report_rows('penaltykill',fetch)
    assert frame.empty and len(calls)==len(receipts)==1


def test_large_season_restarts_before_deep_offsets():
    rows=[dict(gameId=i//2,teamId=i%2) for i in range(2640)]
    def fetch(url):
        q=parse_qs(urlparse(url).query)
        start=int(q['start'][0])
        assert start<800 and int(q['limit'][0])==100
        exp=q['cayenneExp'][0]
        after=int(exp.split('gameId>')[1]) if 'gameId>' in exp else -1
        window=[r for r in rows if r['gameId']>after]
        return json.dumps(dict(data=window[start:start+100],total=len(window))),{}
    frame,receipts=m.report_rows('summary',fetch)
    assert frame.to_dict('records')==rows and len(receipts)==27


def test_current_download_propagates_bad_request(monkeypatch):
    import download_team_game_stats as downloader
    def reject(url,**kwargs):
        assert 'limit=100' in url
        raise downloader.requests.HTTPError('400')
    monkeypatch.setattr(downloader.requests,'get',reject)
    with pytest.raises(downloader.requests.HTTPError):
        downloader.fetch('summary','20262027')


def test_oversized_season_odd_cap():
    rows=[dict(gameId=i//2,teamId=i%2) for i in range(3000)]
    def fetch(url):
        q=parse_qs(urlparse(url).query)
        start=int(q['start'][0])
        assert start<800
        exp=q['cayenneExp'][0]
        after=int(exp.split('gameId>')[1]) if 'gameId>' in exp else -1
        window=[r for r in rows if r['gameId']>after]
        return json.dumps(dict(data=window[start:start+73],total=len(window))),{}
    assert m.report_rows('summary',fetch)[0].to_dict('records')==rows


@pytest.mark.parametrize('status,n',[(400,1),(403,1),(429,1),(302,1),(503,3)])
def test_stop(monkeypatch,status,n):
    calls=[]
    def get(url,**kw):
        assert kw['timeout']==(5,30) and not kw['allow_redirects']
        calls.append(url)
        return type('Response',(),dict(status_code=status,headers={}))()
    monkeypatch.setattr(m.requests,'get',get)
    monkeypatch.setattr(m.time,'sleep',lambda x:None)
    with pytest.raises(m.requests.HTTPError,match=str(status)):m.request_page('test')
    assert len(calls)==n


def test_recover(monkeypatch):
    calls=[]
    def get(*a,**kw):
        calls.append(1)
        if len(calls)==1:raise m.requests.Timeout()
        return type('Response',(),dict(status_code=200,content=b'ok'))()
    monkeypatch.setattr(m.requests,'get',get)
    monkeypatch.setattr(m.time,'sleep',lambda x:None)
    assert m.request_page('test')==b'ok'


@pytest.mark.parametrize('report',list(m.FIELDS))
def test_exact_final_sides(monkeypatch,report):
    gid=2026020001
    finals=m.pd.DataFrame([dict(game_id=gid,home_id=1,away_id=2)])
    frame=m.pd.DataFrame([dict(gameId=gid,teamId=i,homeRoad=s,**dict.fromkeys(m.FIELDS[report],1)) for i,s in [(1,'H'),(2,'R')]])
    m.validate_report(report,frame,'20262027',finals)
    for bad in (frame.iloc[:1],frame.assign(teamId=[2,1]),frame.drop(columns=m.FIELDS[report][0])):
        with pytest.raises(ValueError):m.validate_report(report,bad,'20262027',finals)


def test_club_orientations():
    teams=[str(i) for i in range(1,33)]
    games={2026020000+i:dict(home_team=str(i),away_team=str(i+1),home_id=i,away_id=i+1,start_time_utc='2027-01-01T00:00:00Z') for i in range(1,33,2)}
    clubs={k:[v['home_team'],v['away_team']] for k,v in games.items()}
    m.validate_clubs(games,clubs,teams)
    clubs[2026020001].pop()
    with pytest.raises(ValueError):m.validate_clubs(games,clubs,teams)
