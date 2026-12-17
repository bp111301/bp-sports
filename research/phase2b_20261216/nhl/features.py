"""Auditable prior-game shot geometry; deliberately not an expected-goals model."""
from pathlib import Path
import json,math
import pandas as pd

def normalize(game, expected_game_id=None):
 if game.get("gameState") not in ["OFF","FINAL"]:raise ValueError("Incomplete game")
 if expected_game_id is not None and str(game.get("id"))!=str(expected_game_id):raise ValueError("Game identity mismatch")
 ids=[p["playerId"] for p in game.get("rosterSpots",[])]
 if len(ids)!=len(set(ids)):raise ValueError("Duplicate roster identity")
 h,a=game['homeTeam']['id'],game['awayTeam']['id']
 if h==a:raise ValueError('Duplicate team identities')
 roster={p['playerId']:(p['teamId'],p['positionCode']) for p in game.get('rosterSpots',[])}
 rows=[];goalies={};invalid=0
 for t in [h,a]:
  shots=[];attempts=0;pp=0;pk=0;valid_situations=0;orientation_missing=0;unknown_situations=0
  for event in game['plays']:
   if event['periodDescriptor'].get('periodType')=='SO':continue
   d=event.get('details',{});kind=event['typeDescKey'];owner=d.get('eventOwnerTeamId')
   if kind not in ['shot-on-goal','goal','missed-shot']:continue
   if owner not in [h,a]:invalid+=1;continue
   if owner!=t:continue
   attempts+=1
   side=event.get('homeTeamDefendingSide')
   if d.get('xCoord') is not None and d.get('yCoord') is not None and side in ['left','right']:
    home_attack=89 if side=='left' else -89
    attack=home_attack if owner==h else -home_attack
    distance=math.hypot(attack-d['xCoord'],d['yCoord']);shots.append(distance)
   else:orientation_missing+=1
   code=event.get('situationCode','')
   if len(code)==4 and code.isdigit() and code[0]==code[3]=='1' and all(3<=int(n)<=5 for n in code[1:3]):
    valid_situations+=1
    own,opp=(int(code[2]),int(code[1])) if t==h else (int(code[1]),int(code[2]));pp+=own>opp;pk+=own<opp
   else:unknown_situations+=1
   gid=d.get('goalieInNetId')
   if kind in ['shot-on-goal','goal'] and gid is not None:
    if gid not in roster or roster[gid]!=(a if t==h else h,'G'):raise ValueError('Goalie identity mismatch')
    g=goalies.setdefault(gid,{'shots_against':0,'goals_against':0,'team_id':roster[gid][0]});g['shots_against']+=1;g['goals_against']+=kind=='goal'
  rows.append({'game_id':game['id'],'date':game['gameDate'],'season':game['season'],'team_id':t,'home':t==h,'attempts':attempts,'coordinate_attempts':len(shots),'orientation_missing_attempts':orientation_missing,'unknown_situation_attempts':unknown_situations,'near_net_share':sum(x<25 for x in shots)/len(shots) if shots else None,'mean_shot_distance':sum(shots)/len(shots) if shots else None,'pp_attempts':pp if valid_situations else None,'pk_attempts':pk if valid_situations else None,'publication_time':None,'eligibility':'research_only_retrospective'})
 return rows,[dict(game_id=game['id'],date=game['gameDate'],goalie_id=k,save_percentage=1-v['goals_against']/v['shots_against'],**v,scenario='observed_postgame_goalie_not_pregame_confirmation') for k,v in goalies.items()],invalid

def rolling(rows, complete_team_seasons=frozenset()):
 d=pd.DataFrame(rows)
 if 'season' not in d:d['season']='unknown'
 d=d.sort_values(['team_id','date','game_id']);out=[]
 for r in d.to_dict('records'):
  prior=d[(d.team_id==r['team_id'])&(d.season==r['season'])&(d.date<r['date'])].tail(5)
  complete=(r['team_id'],str(r['season'])) in complete_team_seasons
  gap=max((pd.Timestamp(r['date'])-pd.Timestamp(prior.date.max())).days-1,0) if len(prior) else None
  out.append({'game_id':r['game_id'],'team_id':r['team_id'],'season':r['season'],'date':r['date'],'prior_games':len(prior),'source_max_date':prior.date.max() if len(prior) else None,'near_net_share_5':prior.near_net_share.mean() if len(prior) else None,'shot_distance_5':prior.mean_shot_distance.mean() if len(prior) else None,'rest_days':gap if complete else None,'observed_gap_days':gap,'complete_schedule_history':complete,'history_scope':'complete supplied SEA season' if complete else 'partial supplied team history; gap is not rest','season_policy':'reset each season, no carryover','eligibility':'B limited research; publication clocks unavailable'})
 return pd.DataFrame(out)
