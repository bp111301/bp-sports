"""Known schedule-only rest/B2B context; never infer actual travel or future results."""
from datetime import datetime
from research.phase2d_20261217 import nhl_compatible as model

def schedule_context(snapshot,target):
 date=model.day(target['startTimeUTC']);out={}
 for team in model.ordered_ids(target):
  past=[g for g in snapshot['games'] if g['id']!=target['id'] and team in model.ordered_ids(g) and model.day(g['startTimeUTC'])<date]
  prior=max((model.day(g['startTimeUTC']) for g in past),default=None)
  gap=(datetime.fromisoformat(date)-datetime.fromisoformat(prior)).days if prior else None
  rest=min(max(gap-1,0),7) if gap is not None else None
  out[str(team)]={'prior_known_scheduled_utc_date':prior,'scheduled_date_gap_days':gap,'frozen_scheduled_rest_days':rest,'scheduled_back_to_back':rest==0 if rest is not None else None,'basis':'exact prior provider schedule UTC dates, same as frozen recurrence; not actual travel, game completion or target performance'}
 return out
