"""Validated prefix-only history. Actual raw payloads are never edited."""
import copy,math
from datetime import datetime,timezone
from research.phase2b_20261216.nhl.features import normalize,rolling
import pandas as pd
START=datetime(2024,10,4,tzinfo=timezone.utc);END=datetime(2025,1,1,tzinfo=timezone.utc)
def extract(game,expected):
 if game.get('gameType')!=2 or game.get('season')!=20242025:raise ValueError('Wrong season/game type')
 if (game['id'],game['homeTeam']['id'],game['awayTeam']['id'])!=(expected['id'],expected['homeTeam']['id'],expected['awayTeam']['id']):raise ValueError('Schedule orientation/identity mismatch')
 start=datetime.fromisoformat(game['startTimeUTC'].replace('Z','+00:00'))
 if start.tzinfo is None or not START<=start<END:raise ValueError('Outside aware prefix cutoff')
 if start!=datetime.fromisoformat(expected['startTimeUTC'].replace('Z','+00:00')):raise ValueError('Schedule start mismatch')
 safe=copy.deepcopy(game);invalid=0
 for event in safe['plays']:
  if event.get('typeDescKey') not in ['shot-on-goal','goal','missed-shot']:continue
  d=event.get('details',{});x=d.get('xCoord');y=d.get('yCoord')
  if x is not None and y is not None and (type(x) not in [int,float] or type(y) not in [int,float] or not math.isfinite(x+y) or abs(x)>100 or abs(y)>42.5):d['xCoord']=None;d['yCoord']=None;invalid+=1
 rows,goalies,bad=normalize(safe,expected_game_id=expected['id'])
 for row in rows+goalies:
  row['provider_game_date']=row['date'];row['date']=start.date().isoformat();row['event_start_utc']=start.isoformat();row['prefix_start_utc']=START.isoformat();row['prefix_end_utc_exclusive']=END.isoformat();row['history_scope']='regularseason UTCprefix only';row['provider_neutral_site']=expected.get('neutralSite')
 return rows,goalies,dict(invalid_ownership=bad,invalid_coordinates=invalid)
def build(rows,expected_games):
 d=pd.DataFrame(rows)
 if d.duplicated(['game_id','team_id']).any():raise ValueError('Duplicate team-game records')
 expected={}
 for g in expected_games:
  for team in [g['homeTeam']['id'],g['awayTeam']['id']]:expected.setdefault(team,set()).add(g['id'])
 complete={(team,'20242025') for team,ids in expected.items() if set(d.loc[d.team_id.eq(team),'game_id'])==ids}
 f=rolling(rows,complete)
 for name in ['pp_attempts','pk_attempts']:
  f[name+'_5']=[d.loc[d.team_id.eq(r.team_id)&d.season.eq(r.season)&d.date.lt(r.date)].sort_values(['date','game_id']).tail(5)[name].mean() for r in f.itertuples()]
 f['prediction_cutoff_assumption']='target scheduledstart, entiretargetUTCdayexcluded; gamecompletion/publicationvintageunverified; not earlydayPITproof'
 f['history_scope']='complete UTCseason prefix only wherecompleteflagtrue; no Jan-Apr coverage';f['prefix_start_utc']=START.isoformat();f['prefix_end_utc_exclusive']=END.isoformat()
 return f
