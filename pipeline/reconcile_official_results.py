"""Bounded official score reconciliation; reads forecasts, appends sidecars only.

Default 7-day window, at most 1,000 events, four concurrent requests. The observed
combined NBA/CBB historical peak is 431 finals per rolling seven days; the bound
allows normal busy weeks without truncating coverage. Older previously corrected
events and the unresolved opponent incident remain included. Exceeding the bound
fails explicitly rather than silently omitting supported events.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import requests

if __package__ in (None, ''):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pipeline.result_corrections import official_observation, build_correction, append_correction, project_scores
from pipeline.semantic_state import write_json_if_changed

BRANCHES={'NBA':'nba-v1-research','CBB':'cbb-v1-research'}

def load_branch(sport):
    ref=subprocess.check_output(['git','rev-parse',f'origin/{BRANCHES[sport]}'],text=True).strip()
    def read(path):
        return subprocess.check_output(['git','show',f'{ref}:{path}'],text=True)
    if sport=='CBB':
        rows=json.loads(read('data/cbb/prospective/prediction_ledger.json'))
    else:
        predictions=[json.loads(x) for x in read('data/nba/prospective/predictions.jsonl').splitlines() if x.strip()]
        results={str(r['game_id']):r for r in (json.loads(x) for x in read('data/nba/prospective/results.jsonl').splitlines() if x.strip())}
        rows=[{**p,**results.get(str(p['game_id']),{})} for p in predictions]
    return rows,ref


def reconcile(rows_by_sport, corrections_path, fetch, now, lookback_days=7, max_events=1000):
    path=Path(corrections_path)
    corrections=[json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.exists() else []
    tracked={(r['sport'],r['game_id']) for r in corrections}|{('CBB','401920567')}
    candidates=[]
    for sport,rows in rows_by_sport.items():
        for row in rows:
            game_id=str(row['game_id'])
            if row.get('home_score') is None and (sport,game_id) not in tracked:continue
            start=datetime.fromisoformat(row['start_time_utc'].replace('Z','+00:00'))
            if start>now:continue
            if start < now-timedelta(days=lookback_days) and (sport,game_id) not in tracked:continue
            candidates.append((sport,game_id,row))
    candidates.sort(key=lambda r:(r[2]['start_time_utc'],r[0],r[1]),reverse=True)
    if len(candidates)>max_events:
        raise ValueError(f'Reconciliation limit exceeded: {len(candidates)} > {max_events}; increase bound explicitly')
    def observe(item):
        sport,gid,row=item
        try:
            league='nba' if sport=='NBA' else 'mens-college-basketball'
            url=f'https://site.api.espn.com/apis/site/v2/sports/basketball/{league}/summary?event={gid}'
            return item,official_observation(fetch(url),sport,gid,url),None
        except Exception as error:return item,None,str(error)
    issues=[];appended=0
    for (sport,gid,row),official,error in ThreadPoolExecutor(max_workers=4).map(observe,candidates):
        if error:
            issues.append({'sport':sport,'game_id':gid,'reason':error});continue
        home=str(row.get('home_team_id',row.get('home_id')));away=str(row.get('away_team_id',row.get('away_id')))
        if set(official['scores'])!={home,away}:
            issues.append({'sport':sport,'game_id':gid,'state':'identity_review','saved_team_ids':[home,away],
                           'official_team_ids':sorted(official['scores']),'source':official['source']});continue
        if row.get('home_score') is None or row.get('away_score') is None:
            # Grading remains the responsibility of the separate final checker.
            continue
        original={'sport':sport,'game_id':gid,'scores':{home:row['home_score'],away:row['away_score']}}
        current=project_scores(original,corrections)
        event=build_correction(current,official,'Authoritative score recheck; preserved original settlement',now.isoformat())
        if event and max(current['scores'],key=current['scores'].get)!=max(official['scores'],key=official['scores'].get):
            event['review_status']='manual_review_required'
            issues.append({'sport':sport,'game_id':gid,'state':'manual_review_required',
                           'reason':'Official correction changes winner; saved grading preserved','source':official['source']})
            # Rebuild content-addressed identity after changing review disposition.
            import hashlib
            content={k:v for k,v in event.items() if k not in ('correction_id','verified_at_utc')}
            event['correction_id']=hashlib.sha256(json.dumps(content,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        if append_correction(path,event):
            corrections.append(event);appended+=1
    return {'status':'degraded' if issues else 'success','events_checked':len(candidates),
            'issues':sorted(issues,key=lambda r:(r['sport'],r['game_id']))},appended


def fetch(url):
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    with requests.Session() as session:
        session.mount('https://',HTTPAdapter(max_retries=Retry(total=2,backoff_factor=1,status_forcelist=[429,500,502,503,504])))
        response=session.get(url,timeout=30);response.raise_for_status();return response.json()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--lookback-days',type=int,default=7)
    parser.add_argument('--max-events',type=int,default=1000);args=parser.parse_args()
    rows={};refs={}
    for sport in BRANCHES:rows[sport],refs[sport]=load_branch(sport)
    now=datetime.now(timezone.utc)
    health,count=reconcile(rows,'data/reliability/result_corrections.jsonl',fetch,now,args.lookback_days,args.max_events)
    # Source refs are operational evidence in logs; unrelated branch commits must
    # not create durable changes when observations are identical.
    health['checked_at_utc']=now.isoformat()
    write_json_if_changed('data/reliability/correction_health.json',health)
    print(json.dumps({'source_refs':refs,'new_corrections':count,**health},indent=2))
    if any('state' not in issue for issue in health['issues']):raise SystemExit(1)

if __name__=='__main__':main()
