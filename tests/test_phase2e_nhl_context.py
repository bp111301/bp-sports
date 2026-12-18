from research.phase2e_20261217.nhl_context import schedule_context

def g(i,day,home=6,away=19):return {'id':i,'season':20262027,'startTimeUTC':day+'T00:00:00Z','homeTeam':{'id':home},'awayTeam':{'id':away}}

def test_known_previous_day_schedule_marks_b2b_without_actual_participants():
 target=g(3,'2026-12-18');snapshot={'games':[g(1,'2026-12-17',6,68),g(2,'2026-12-15',19,12),target]}
 context=schedule_context(snapshot,target)
 assert context['6']['scheduled_back_to_back'] is True and context['6']['frozen_scheduled_rest_days']==0
 assert context['19']['scheduled_back_to_back'] is False and context['19']['frozen_scheduled_rest_days']==2

def test_target_or_later_day_never_supplies_prior_rest():
 target=g(3,'2026-12-18');context=schedule_context({'games':[target,g(4,'2026-12-19')]},target)
 assert context['6']['prior_known_scheduled_utc_date'] is None
 assert context['6']['scheduled_back_to_back'] is None
