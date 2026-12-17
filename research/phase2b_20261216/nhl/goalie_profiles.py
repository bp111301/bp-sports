"""Conditional historical goalie profiles; never infer a pregame starter from a box score."""
from datetime import datetime,timezone,timedelta
import math,re

def aware(value):
 d=datetime.fromisoformat(str(value).replace('Z','+00:00'))
 if d.tzinfo is None:raise ValueError('Timezone-aware clock required')
 return d.astimezone(timezone.utc)

def asof_goalie_profile(observations,*,cutoff,scenario='unknown',goalie_id=None,team_id=None,target_game_id=None,announcement=None):
 clock=aware(cutoff)
 if scenario not in ['unknown','projected','confirmed']:raise ValueError('Invalid starter scenario')
 base={'scenario':scenario,'eligible':False,'rest_days':None,'history_scope':'partial SEA-opponent sample; workload/gap are observed only','eligibility_class':'B reconstructed event chronology; historical publication unverified'}
 if scenario=='unknown':return dict(base,reason='Starter unknown; no box-score inference')
 if goalie_id is None or team_id is None or target_game_id is None:return dict(base,reason='Canonical goalie/team/target identity required')
 a=announcement or {};kind='pregame_starter_projection' if scenario=='projected' else 'pregame_starter_announcement'
 if a.get('evidence_type')!=kind or a.get('identity_validated') is not True:return dict(base,reason='Independent pregame evidence required; postgame starter forbidden')
 if (a.get('goalie_id'),a.get('team_id'),a.get('target_game_id'))!=(goalie_id,team_id,target_game_id):return dict(base,reason='Announcement identity mismatch')
 if not a.get('source_url') or not re.fullmatch('[a-f0-9]{64}',str(a.get('payload_sha256',''))):return dict(base,reason='Source receipt/hash required')
 try:
  if aware(a['publication_time'])>clock or aware(a['first_observed_time'])>clock:return dict(base,reason='Announcement arrived after cutoff')
 except (KeyError,ValueError,TypeError):return dict(base,reason='Aware publication and observation clocks required')
 prior=[];blocked=0
 for r in observations:
  if r.get('goalie_id')!=goalie_id or str(r.get('game_id'))==str(target_game_id):continue
  try:t=aware(r['event_start_utc'])
  except (KeyError,ValueError,TypeError):blocked+=1;continue
  # Full UTC-day embargo prevents same-game/later-game or same-day partial information.
  if t.date()>=clock.date():continue
  shots=r.get('shots_against');goals=r.get('goals_against')
  if not isinstance(shots,(int,float)) or not isinstance(goals,(int,float)) or not math.isfinite(shots+goals) or shots<=0 or not 0<=goals<=shots:blocked+=1;continue
  prior.append((t,r))
 if not prior:return dict(base,reason='No eligible prior observations with precise aware event clocks',blocked_observations=blocked)
 prior.sort(key=lambda x:x[0]);recent=prior[-5:];shots=sum(r['shots_against'] for _,r in recent);goals=sum(r['goals_against'] for _,r in recent);week=[r for t,r in prior if t>=clock-timedelta(days=7)]
 return dict(base,eligible=True,goalie_id=goalie_id,team_id=team_id,target_game_id=target_game_id,reason='Conditional prior-event profile; not verified historical publication vintage',prior_appearances=len(prior),recent_appearances=len(recent),weighted_save_percentage=1-goals/shots,observed_shots_last5=shots,observed_appearances_last7days=len(week),observed_shots_last7days=sum(r['shots_against'] for r in week),observed_gap_days=(clock.date()-prior[-1][0].date()).days,source_max_event_utc=prior[-1][0].isoformat(),blocked_observations=blocked)
