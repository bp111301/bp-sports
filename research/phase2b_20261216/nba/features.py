"""Player profiles from prior dates only; no injury probabilities or target minutes."""
import pandas as pd
import numpy as np
STATES={'available','probable','questionable','doubtful','out','unknown'}
def availability_state(value):
 v=str(value).strip().lower()
 return v if v in STATES else 'unknown'
def canonical_player(provider_id):
 s=str(provider_id)
 if not s.isdigit() or int(s)<=0:raise ValueError('Invalid provider athlete ID')
 return 'espn:athlete:'+s

def aware_event_times(frame):
 if 'game_date_time' not in frame:raise ValueError('Missing aware event clock')
 values=[]
 for value in frame.game_date_time:
  time=pd.Timestamp(value)
  if pd.isna(time) or time.tzinfo is None:raise ValueError('Missing or naive event clock')
  values.append(time.tz_convert('UTC'))
 return pd.Series(values,index=frame.index,dtype='datetime64[ns, UTC]')

def validate_ownership(frame):
 if frame.duplicated(['athlete_id','game_id']).any():raise ValueError('Duplicate or conflicting player-game ownership')
 if (frame.team_id==frame.opponent_team_id).any():raise ValueError('Invalid ordered team identity')

def profiles(frame):
 d=frame.copy();keys=['season','team_id','athlete_id','game_id']
 validate_ownership(d)
 if (d.team_id==d.opponent_team_id).any() or d[keys].isna().any().any():raise ValueError('Invalid ordered team/player identity')
 d['canonical_player_id']=d.athlete_id.map(canonical_player);d['event_time_utc']=aware_event_times(d);d['event_date']=d.event_time_utc.dt.floor('D')
 # Full-day batching: current/future games cannot contribute; transfers reset team profile.
 group=['season','team_id','athlete_id'];daily=d.groupby(group+['event_date'],as_index=False).agg(minutes=('minutes','mean'),points=('points','mean'),fga=('field_goals_attempted','mean'),fta=('free_throws_attempted','mean'),turnovers=('turnovers','mean'),source_event_time=('event_time_utc','max'))
 result=[]
 for _,part in daily.groupby(group,sort=False):
  part=part.sort_values('event_date').copy();part['history_games']=np.arange(len(part));part['source_max_date']=part.event_date.shift(1);part['source_max_event_time_utc']=part.source_event_time.shift(1)
  for c in ['minutes','points','fga','fta','turnovers']:part['prior_'+c+'_mean5']=part[c].shift(1).rolling(5,min_periods=1).mean()
  result.append(part.drop(columns=['minutes','points','fga','fta','turnovers','source_event_time']))
 z=d[keys+['event_date','canonical_player_id','home_away','game_date_time']].merge(pd.concat(result),on=group+['event_date'],validate='many_to_one');assert (z.source_max_date.dropna()<z.loc[z.source_max_date.notna(),'event_date']).all()
 z['prior_usage_proxy']=z.prior_fga_mean5+.44*z.prior_fta_mean5+z.prior_turnovers_mean5
 z['data_category']='conservatively_reconstructed';z['publication_at_utc']=None
 return z

def redistribute_minutes(expected_minutes,absent_ids):
 """Mechanical hypothesis only: no inference of injury impact or availability."""
 x={str(k):float(v) for k,v in expected_minutes.items()}
 if any(not np.isfinite(v) or v<0 for v in x.values()):raise ValueError('Invalid prior minute estimates')
 if not set(absent_ids)<=set(x):raise ValueError('Unknown absent player identity')
 lost=sum(x[k] for k in absent_ids);remaining=sum(v for k,v in x.items() if k not in absent_ids)
 if remaining==0 and lost:raise ValueError('No validated replacements')
 return {k:0. if k in absent_ids else v+(lost*v/remaining if remaining else 0.) for k,v in x.items()}

def asof_player_profile(history,athlete_id,team_id,cutoff,season=None):
 """Caller must independently supply a roster identity known at cutoff."""
 cutoff=pd.Timestamp(cutoff)
 if cutoff.tzinfo is None:raise ValueError('Aware cutoff required')
 validate_ownership(history)
 if season is None:
  seasons=history.season.dropna().unique()
  if len(seasons)!=1:raise ValueError('Explicit target season required for mixed season history')
  season=seasons[0]
 day=cutoff.tz_convert('UTC').floor('D');dates=aware_event_times(history)
 rows=history[(history.athlete_id==athlete_id)&(history.team_id==team_id)&(history.season==season)&(dates<day)].copy()
 if rows.empty:return {'minutes_mean5':None,'history_games':0,'missing_reason':'no_verified_prior_player_team_history'}
 rows=rows.assign(day=dates.loc[rows.index]).sort_values('day').tail(5)
 return {'minutes_mean5':float(rows.minutes.mean()) if rows.minutes.notna().any() else None,'history_games':len(rows),'source_max_date':rows.day.max().isoformat(),'target_roster_known':False}
