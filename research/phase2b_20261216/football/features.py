"""Pregame reconstruction from strictly earlier games; never guessed starters."""
import pandas as pd,numpy as np

def identity(game_id,away,home):
 return isinstance(game_id,str) and game_id.split('_')[-2:]==[str(away),str(home)] and away!=home

def previous_rows(frame,cutoff,team=None):
 cutoff=pd.Timestamp(cutoff)
 if cutoff.tzinfo is None:raise ValueError('aware cutoff required')
 dates=pd.to_datetime(frame['event_date'],utc=True)
 mask=dates.dt.floor('D')<cutoff.tz_convert('UTC').floor('D')
 if team is not None:mask&=frame['team'].eq(team)
 return frame.loc[mask].sort_values('event_date')

def safe_ratio(a,b):return None if not np.isfinite(a) or not np.isfinite(b) or b<=0 else float(a/b)

def nfl_features(schedule,players,snaps):
 s=schedule[(schedule.season==2024)&schedule.game_type.eq('REG')].copy()
 assert s.game_id.is_unique
 if not all(identity(r.game_id,r.away_team,r.home_team) for r in s.itertuples()):raise ValueError('canonical schedule identity mismatch')
 game={r.game_id:r for r in s.itertuples()};q=players[players.position.eq('QB')&players.season_type.eq('REG')].copy();q=q.merge(s[['season','week','away_team','home_team','gameday','game_id']],on=['season','week']);q=q[(q.recent_team==q.away_team)|(q.recent_team==q.home_team)];q=q.rename(columns={'recent_team':'team','gameday':'event_date'})
 if q.duplicated(['game_id','player_id']).any():raise ValueError('duplicate player game')
 q=q[q.player_id.notna()];line=snaps[snaps.position.isin(['T','G','C','OL','LT','RT','LG','RG'])&snaps.game_id.isin(game)&snaps.offense_snaps.gt(0)].copy();line['event_date']=line.game_id.map(lambda x:game[x].gameday)
 if line.duplicated(['game_id','team','pfr_player_id']).any():raise ValueError('duplicate line player game')
 if line.pfr_player_id.isna().any():raise ValueError('missing line ID')
 output=[]
 for r in s.itertuples():
  cutoff=pd.Timestamp(r.gameday,tz='UTC')
  for team in [r.away_team,r.home_team]:
   history=previous_rows(q,cutoff,team);days=history.event_date.unique()[-3:];a=history[history.event_date.isin(days)];old=previous_rows(line,cutoff,team);lastdays=old.event_date.unique()[-2:];ret=None
   if len(lastdays)==2:
    one=set(old.loc[old.event_date.eq(lastdays[0]),'pfr_player_id']);two=set(old.loc[old.event_date.eq(lastdays[1]),'pfr_player_id']);ret=len(one&two)/len(one|two) if one|two else None
   output.append({'game_id':r.game_id,'team':team,'event_date':r.gameday,'season':2024,'game_type':'REG','month':r.gameday[:7],'venue_class':r.location,'source_history_max_date':str(history.event_date.max()) if len(history) else None,'qb_history_games':len(days),'qb_prior3_epa_per_dropback':safe_ratio(a.passing_epa.sum(min_count=len(a)),(a.attempts+a.sacks).sum()) if len(a) else None,'qb_prior3_completion':safe_ratio(a.completions.sum(min_count=len(a)),a.attempts.sum(min_count=len(a))) if len(a) else None,'qb_prior3_sack_rate':safe_ratio(a.sacks.sum(min_count=len(a)),(a.attempts+a.sacks).sum()) if len(a) else None,'qb_prior3_rush_epa_per_carry':safe_ratio(a.rushing_epa.sum(min_count=len(a)),a.carries.sum(min_count=len(a))) if len(a) else None,'ol_prior_two_game_retention':ret,'participant_semantics':'prior completed-game QB/OL contributors only; target starting lineup unknown','starter_status':'unknown','publication_time':None,'eligibility':'conservatively reconstructed; provider revision vintage unverified'})
 return pd.DataFrame(output),q,line

def canonical_cfb_id(value):
 if value is None or pd.isna(value) or isinstance(value,(bool,np.bool_)):raise ValueError('missing/invalid team ID')
 try:
  number=float(value)
  if not np.isfinite(number) or number<=0 or number!=int(number):raise ValueError('invalid team ID')
 except (TypeError,ValueError):raise ValueError('invalid team ID')
 return str(int(number))

def neutral_flag(value):
 if value is None or pd.isna(value):return None
 if isinstance(value,(bool,np.bool_)):return bool(value)
 if isinstance(value,str) and value.lower() in ('true','false'):return value.lower()=='true'
 if isinstance(value,(int,np.integer)) and value in (0,1):return bool(value)
 raise ValueError('invalid neutral flag')

def cfb_time_semantics(value):
 """Calendar labels never establish midnight kickoff or exact as-of eligibility."""
 text=str(value)
 if len(text)==10 and text[4]=='-' and text[7]=='-':
  return {'event_date':text,'event_time':None,'event_date_granularity':'date_only','exact_event_timestamp_available':False,'precise_asof_eligible':False}
 t=pd.Timestamp(value)
 if t.tzinfo is None:raise ValueError('precise event clock lacks timezone')
 return {'event_date':t.date().isoformat(),'event_time':t.tz_convert('UTC').isoformat(),'event_date_granularity':'timestamp','exact_event_timestamp_available':True,'precise_asof_eligible':False}

def cfb_schedule_features(games,*,complete_team_seasons=frozenset()):
 if games.game_id.duplicated().any():raise ValueError('duplicate schedule')
 out=[];history={}
 for date,day in games.sort_values('start_date').groupby(pd.to_datetime(games.sort_values('start_date').start_date,utc=True).dt.floor('D')):
  pending=[]
  for r in day.itertuples():
   home_id=canonical_cfb_id(r.home_team_id);away_id=canonical_cfb_id(r.away_team_id)
   if home_id==away_id:raise ValueError('same team')
   neutral=neutral_flag(r.neutral_site)
   for side in ['home','away']:
    tid=canonical_cfb_id(getattr(r,side+'_team_id'));key=(int(r.season),tid);past=history.get(key,[]);out.append({'game_id':str(r.game_id),'team_id':tid,'date':str(date.date()),'season':int(r.season),'game_type':getattr(r,'game_type','unknown'),'model_scope':'regular_fbs' if getattr(r,'game_type','unknown')=='regular' and getattr(r,'home_classification',None)=='fbs' and getattr(r,'away_classification',None)=='fbs' else 'unsupported_by_frozen_CFB_V1','month':str(date.date())[:7],'side':side,'neutral_site':neutral,'venue_id':None if pd.isna(r.venue_id) else str(r.venue_id),'classification':getattr(r,side+'_classification',None),'observed_gap_days':int((date-past[-1][0]).days) if past else None,'rest_days':max(0,int((date-past[-1][0]).days)-1) if past and key in complete_team_seasons else None,'history_completeness':'independently_validated' if key in complete_team_seasons else 'unverified','prior_games':len(past),'prior3_scoring_mean':float(np.mean([x[1] for x in past[-3:]])) if past else None,'source_history_max_date':str(past[-1][0].date()) if past else None,'eligibility':'reconstructed schedule/history only; season aggregate EPA/weather/QB starter labels excluded'})
    score=getattr(r,side+'_points');
    if pd.notna(score):pending.append((key,date,float(score)))
  for key,dt,score in pending:history.setdefault(key,[]).append((dt,score))
 return pd.DataFrame(out)
