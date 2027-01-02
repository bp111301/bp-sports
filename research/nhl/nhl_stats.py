"""Read complete current-season official NHL reports, with per-page receipts."""
import json
import time
import math
import requests
from urllib.parse import urlencode

import pandas as pd


def report_rows(report,fetch,season='20262027',page_size=100):
    if report not in ('summary','powerplay','penaltykill'):
        raise ValueError('Unsupported NHL team report')
    season=str(season)
    if len(season)!=8 or not season.isdigit() or int(season[4:])!=int(season[:4])+1:
        raise ValueError('Expected consecutive NHL season years')
    if type(page_size)!=int or not 1<=page_size<=100:
        raise ValueError('Page size must be 1–100')
    rows=[];receipts=[];seen=set();total=None
    offset=0
    after=None
    while total is None or len(rows)<total:
        if len(receipts)>=160:
            raise ValueError('NHL page budget exhausted')
        # Restart on a complete game boundary before deep offsets. Keep the
        # first advertised total as a completeness check across all windows.
        if len(rows)-offset >= 800:
            if int(rows[-2]['gameId']) != int(rows[-1]['gameId']):
                # A server cap can split a game. Fetch both teams together.
                partial=rows.pop()
                seen.remove((int(partial['gameId']),int(partial['teamId'])))
            after=int(rows[-1]['gameId'])
            if int(rows[-2]['gameId']) != after:
                raise ValueError('Incomplete NHL game at pagination boundary')
            offset=len(rows)
        query={'isAggregate':'false','isGame':'true','start':len(rows)-offset,'limit':page_size,
               'factCayenneExp':'gamesPlayed>=1','cayenneExp':f'seasonId={season} and gameTypeId=2',
               'sort':json.dumps([{'property':'gameId','direction':'ASC'},
                                  {'property':'teamId','direction':'ASC'}],separators=(',',':'))}
        if after is not None:
            query['cayenneExp']+=f' and gameId>{after}'
        url='https://api.nhle.com/stats/rest/en/team/'+report+'?'+urlencode(query)
        raw,receipt=fetch(url);data=json.loads(raw)
        count=data.get('total');page=data.get('data')
        if isinstance(count,bool) or not isinstance(count,int) or not 0<=count<=10000 or not isinstance(page,list):
            raise ValueError('Invalid official NHL report pagination')
        count+=offset
        if total is not None and count!=total:
            raise ValueError('Official NHL report changed during pagination; retry a fresh snapshot')
        total=count
        if not page and len(rows)<total:
            raise ValueError('Official NHL report truncated before advertised total')
        if len(page)>page_size or total>10000:
            raise ValueError('Oversized NHL response')
        last=(int(rows[-1]['gameId']),int(rows[-1]['teamId'])) if rows else None
        for row in page:
            if not isinstance(row,dict) or any(not str(row.get(k)).isdigit() for k in ('gameId','teamId')):
                raise ValueError('Invalid NHL game/team key')
            identity=(int(row['gameId']),int(row['teamId']))
            if after is not None and identity[0]<=after:
                raise ValueError('NHL report cursor did not advance')
            if identity in seen:
                raise ValueError('Duplicate official NHL report identity across pages')
            if last is not None and identity<=last:
                raise ValueError('Unsorted NHL report')
            last=identity
            seen.add(identity)
        rows.extend(page);receipts.append(receipt)
        if len(rows)>total:
            raise ValueError('Official NHL report exceeds advertised total')
    if len(rows)%2 or any(rows[i]['gameId']!=rows[i+1]['gameId'] for i in range(0,len(rows),2)):
        raise ValueError('Missing opponent row in NHL report')
    return pd.DataFrame(rows),receipts

FIELDS={'summary':('shotsForPerGame','shotsAgainstPerGame','goalsFor','goalsAgainst','faceoffWinPct'),
        'powerplay':('powerPlayGoalsFor','ppOpportunities'),
        'penaltykill':('ppGoalsAgainst','timesShorthanded')}


def request_page(url):
    """Bound retries and never follow redirections or evade a refusal."""
    for attempt in range(3):
        try:
            response=requests.get(url,timeout=(5,30),allow_redirects=False,
                                  headers={'User-Agent':'BP-Sports-Research/1.0'})
        except (requests.Timeout,requests.ConnectionError):
            if attempt==2:raise
            time.sleep(2**attempt)
            continue
        status=response.status_code
        if status==200:return response.content
        if 500<=status<600 and attempt<2 and 'Retry-After' not in response.headers:
            time.sleep(2**attempt)
            continue
        retry=response.headers.get('Retry-After','next authorized run')
        raise requests.HTTPError(f'NHL HTTP {status} at {url}; stopped; retry after {retry}',response=response)


def validate_report(report,frame,season,finals=None):
    """Reject incomplete inputs before the frozen feature builder can impute them."""
    if frame.empty:raise ValueError('Empty NHL '+report)
    observed={}
    for x in frame.to_dict('records'):
        gid=int(x['gameId']);side=x.get('homeRoad')
        if not str(gid).startswith(str(season)[:4]+'02') or side not in ('H','R'):
            raise ValueError(f'Wrong season/type/side {gid}')
        identity=gid,side
        if identity in observed:raise ValueError(f'Duplicate team side {identity}')
        observed[identity]=int(x['teamId'])
        for col in FIELDS[report]:
            value=x.get(col)
            if isinstance(value,bool) or not isinstance(value,(float,int)) or not math.isfinite(value) or value<0 or (col=='faceoffWinPct' and value>1):
                raise ValueError(f'Missing or invalid NHL {report} {col} at {identity}')
    if finals is not None:
        expected={(int(g.game_id),side):int(getattr(g,field)) for g in finals.itertuples()
                  for side,field in (('H','home_id'),('R','away_id'))}
        if expected!=observed:
            sample=sorted(set(expected.items())^set(observed.items()))[:3]
            raise ValueError(f'{report} final coverage or orientation mismatch: {sample}')
    return observed


def validate_clubs(games,clubs,teams):
    ids={(g[side+'_team'],g[side+'_id']) for g in games.values() for side in ('home','away')}
    if len(ids)!=32 or {t for t,i in ids}!=set(teams) or len({i for t,i in ids if i})!=32:
        raise ValueError('Expected 32 unique current NHL teams')
    for gid,g in games.items():
        expected={g['home_team'],g['away_team']}
        if len(expected)!=2 or set(clubs[gid])!=expected or len(clubs[gid])!=2:
            raise ValueError(f'Incomplete or duplicate club coverage for {gid}')
        if not str(gid).startswith('202602') or not g['start_time_utc']:
            raise ValueError(f'Invalid current schedule {gid}')
