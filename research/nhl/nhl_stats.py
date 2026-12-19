"""Read complete current-season official NHL reports, with per-page receipts."""
import json
from urllib.parse import urlencode

import pandas as pd


def report_rows(report,fetch,season='20262027',page_size=100):
    if report not in ('summary','powerplay','penaltykill'):
        raise ValueError('Unsupported NHL team report')
    rows=[];receipts=[];seen=set();total=None
    offset=0
    after=None
    while total is None or len(rows)<total:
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
        for row in page:
            identity=(int(row['gameId']),int(row['teamId']))
            if after is not None and identity[0]<=after:
                raise ValueError('NHL report cursor did not advance')
            if identity in seen:
                raise ValueError('Duplicate official NHL report identity across pages')
            seen.add(identity)
        rows.extend(page);receipts.append(receipt)
        if len(rows)>total:
            raise ValueError('Official NHL report exceeds advertised total')
    return pd.DataFrame(rows),receipts
