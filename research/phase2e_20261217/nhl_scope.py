"""Read-only NHL scope audit using frozen Phase2D weights and pinned cached inputs.

No network, fitting, source-policy override, observation writes or shadow activation.
Cached-source feasibility is not continuous or freshly acquired verification.
"""
from __future__ import annotations
from collections import Counter,defaultdict
from datetime import datetime,timedelta,timezone
from pathlib import Path
from copy import deepcopy
import hashlib,json,math,time
import numpy as np
from research.phase2d_20261217 import nhl_compatible as model
from research.phase2d_20261217.nhl_guarded import guarded_live_features

ROOT=Path(__file__).resolve().parents[2]
E=ROOT/'reports/bp_sports_2_0_phase2e/evidence/nhl'
D=Path('/workspace/bp-phase2d-data/nhl')
VERSION='phase2e-nhl-cached-scope-v1'
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('x') as f:json.dump(value,f,indent=2,allow_nan=False);f.write('\n')
def clock(s):return model.clock(s)
def choose_scope(snapshot,declared_at,*,hours=24,lead_minutes=60):
 if hours<=0 or lead_minutes<0:raise ValueError('positive horizon and nonnegative lead required')
 declared=clock(declared_at);lower=declared+timedelta(minutes=lead_minutes);upper=declared+timedelta(hours=hours)
 rows=[g for g in snapshot['games'] if g.get('gameType')==2 and lower<clock(g['startTimeUTC'])<=upper]
 if len({g['id'] for g in rows})!=len(rows):raise ValueError('duplicate scheduled event in scope')
 return sorted(rows,key=lambda g:(clock(g['startTimeUTC']),g['id']))
def wilson(success,n):
 if n<0 or not 0<=success<=n:raise ValueError('invalid denominator')
 if not n:return None
 z=1.959963984540054;p=success/n;den=1+z*z/n;mid=(p+z*z/(2*n))/den;rad=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 return [max(0.,mid-rad),min(1.,mid+rad)]
def team_history_matrix(snapshot,pbps,statistical_date):
 """All32 exact current provider IDs; a cache hole remains missing, never zero."""
 limit=datetime.fromisoformat(statistical_date)-timedelta(days=1);out=[]
 for team in sorted(model.CURRENT_PROVIDER_IDS):
  rows=[g for g in snapshot['games'] if g.get('season')==20262027 and g.get('gameState') in model.FINALS and team in model.ordered_ids(g) and datetime.fromisoformat(model.day(g['startTimeUTC']))<limit]
  rows.sort(key=lambda g:(clock(g['startTimeUTC']),g['id']));required=[g['id'] for g in rows[-5:]];available=[gid for gid in required if gid in pbps]
  out.append({'provider_team_id':team,'statistical_target_date':statistical_date,'prior_completed_calendar_games':len(rows),'required_prior_game_ids':required,'required_prior_games':5,'available_cached_game_ids':available,'available_cached_games':len(available),'missing_cached_game_ids':[gid for gid in required if gid not in pbps],'complete_five_game_cache':len(required)==5 and len(available)==5,'same_day_order_ambiguous':len({model.day(g['startTimeUTC']) for g in rows})!=len(rows)})
 return out

def assess_game(snapshot,pbps,receipts,target,as_of,*,predictor=guarded_live_features):
 """Every declared target retained even if its deadline expires during the audit."""
 started=time.perf_counter();reasons=[];required=[];history={};audits=[]
 def block(code,reason):
  if not any(x['code']==code and x['reason']==reason for x in reasons):reasons.append({'code':code,'reason':reason})
 out={'game_id':target['id'],'scheduled_start':target['startTimeUTC'],'scheduled_cutoff':(clock(target['startTimeUTC'])-timedelta(minutes=60)).isoformat(),'audit_as_of':clock(as_of).isoformat(),'home_team_id':target['homeTeam']['id'],'away_team_id':target['awayTeam']['id'],'source_schedule_status':target.get('gameState'),'source_schedule_state':target.get('gameScheduleState'),'verification_class':'cached current-season source snapshot, not new source acquisition','candidate_id':'nhl-phase2d-provider-compat-v1-shot_quality+source-guard-v1','calibration_applied':False,'qualification_prediction':False,'shadow_active':False,'raw_home_probability':None,'control_home_probability':None,'actual_prediction_created_at':None}
 try:model.validate_target(target,as_of,pinned=target)
 except Exception as exc:block('invalid_target_or_cutoff',str(exc))
 try:
  history=model.eligible_history_ids(snapshot,target);required=sorted(set(sum(history.values(),[])))
 except Exception as exc:block('prior_calendar_or_identity',str(exc))
 try:model.check_receipts(receipts,as_of)
 except Exception as exc:block('source_receipt_or_freshness',str(exc))
 byid={g['id']:g for g in snapshot['games']};available=[];valid=[]
 for gid in required:
  if gid not in pbps:continue
  available.append(gid)
  try:
   shots,excluded,audit=model.validate_completed_pbp(pbps[gid],byid[gid]);valid.append(gid);audits.append({'game_id':gid,'eligible_attempts':len(shots),'audit':audit,'exclusions':excluded})
  except Exception as exc:block('invalid_prior_event_payload',f'{gid}: {exc}')
 missing=[gid for gid in required if gid not in pbps]
 if missing:block('required_pbp_missing','required embargo-eligible completed-game PBP absent from approved existing cache')
 out.update(required_prior_game_ids=required,required_prior_games=len(required),available_prior_game_ids=available,available_prior_games=len(available),valid_prior_game_ids=valid,history_by_team={str(k):v for k,v in history.items()},missing_prior_game_ids=missing,available_event_observations=sum(x['eligible_attempts'] for x in audits),required_event_observations=None if missing else sum(x['eligible_attempts'] for x in audits),missingness='missing required prior event data' if missing else 'no cache hole identified; validate remaining guards',manpower_available_for_all_required_games=len(valid)==len(required) and bool(required),geometry_available_for_all_required_games=len(valid)==len(required) and bool(required),prior_event_audits=audits,known_target_goalie='not required by frozen candidate; no actual-starter substitution')
 if not reasons:
  try:
   frame,context=predictor(snapshot,pbps,target,receipts,as_of,pinned=target)
   if not np.isfinite(frame[model.FEATURES].to_numpy(dtype=float)).all():raise model.Blocked('nonfinite frozen inputs')
   p=float(model.frozen_game_probability(json.loads((model.FROZEN/'shot_quality_bundle.json').read_text()),frame)[0]);control=float(model.frozen_game_probability(json.loads((model.FROZEN/'rating_control_bundle.json').read_text()),frame)[0]);actual=datetime.now(timezone.utc).isoformat();model.validate_target(target,actual,pinned=target)
   out.update(raw_home_probability=p,control_home_probability=control,actual_prediction_created_at=actual,model_inputs={c:float(frame.iloc[0][c]) for c in model.FEATURES},model_context=context,missingness='all frozen required inputs finite; no imputation',status='operational_testing_only')
  except Exception as exc:block('source_binding_or_inference',str(exc))
 out.update(inference_feasible=not reasons,status=out.get('status','blocked'),blocked_reasons=reasons,audit_seconds=time.perf_counter()-started)
 return out

def load_cached():
 acq=json.loads((D/'acquisition_v2.json').read_text());receipts=deepcopy(acq['source_receipts']);pbps={int(k):v for k,v in acq['pbps'].items()};known={(r['source_url'],r['sha256']) for r in receipts}
 for p in sorted((D/'http/downloads').glob('*/latest.json')):
  r=json.loads(p.read_text())
  if '/play-by-play' not in r.get('source_url',''):continue
  if sha(r['path'])!=r['sha256']:raise model.Blocked('cached raw hash mismatch')
  payload=json.loads(Path(r['path']).read_text());gid=int(payload['id'])
  if gid in pbps and pbps[gid]!=payload:raise model.Blocked('conflicting cached PBP revisions')
  pbps[gid]=payload
  if (r['source_url'],r['sha256']) not in known:receipts.append(r);known.add((r['source_url'],r['sha256']))
 for r in receipts:
  if sha(r['path'])!=r['sha256']:raise model.Blocked('cached input hash mismatch')
 return acq,pbps,receipts

def verify_parent():
 spec=ROOT/'reports/bp_sports_2_0_phase2d/evidence/nhl/adapter_manifest_v1.json';manifest=json.loads(spec.read_text());checks=model.verify_frozen();model.verify_current_identity_evidence()
 for p,k in [('adapter_path','adapter_source_sha256'),('guard_path','guard_source_sha256')]:
  if sha(ROOT/manifest[p])!=manifest[k]:raise model.Blocked('frozen Phase2D source changed')
 prior=ROOT/'reports/bp_sports_2_0_phase2d/evidence/nhl/archived_parity_v2.json';audit=json.loads(prior.read_text())
 if not audit['passed']:raise model.Blocked('inherited archived parity did not pass')
 acq,pbps,receipts=load_cached();old=json.loads((ROOT/'reports/bp_sports_2_0_phase2d/evidence/nhl/operational_smoke_v3.json').read_text())
 row,_=guarded_live_features(acq['snapshot'],{int(k):v for k,v in acq['pbps'].items()},acq['target'],acq['source_receipts'],old['feature_asof'],pinned=acq['target'])
 p=float(model.frozen_game_probability(json.loads((model.FROZEN/'shot_quality_bundle.json').read_text()),row)[0]);control=float(model.frozen_game_probability(json.loads((model.FROZEN/'rating_control_bundle.json').read_text()),row)[0])
 assert abs(p-old['raw_home_probability'])<1e-12 and abs(control-old['research_control_home_probability'])<1e-12
 return {'verified_at':datetime.now(timezone.utc).isoformat(),'frozen_checks':checks,'adapter_manifest':{'path':str(spec.relative_to(ROOT)),'sha256':sha(spec)},'archived_parity_evidence':{'path':str(prior.relative_to(ROOT)),'sha256':sha(prior)},'archived_parity_reused':True,'archived_games':audit['archived_games'],'archived_attempts':audit['archived_shots'],'existing_operational_replay_candidate_absolute_error':abs(p-old['raw_home_probability']),'existing_operational_replay_control_absolute_error':abs(control-old['research_control_home_probability']),'replay_classification':'archived replay of prior actual operational record; NOT a recreated prospective forecast','new_source_requests':0,'weights_modified':False}

def run():
 E.mkdir(parents=True,exist_ok=True);protocol=json.loads((E/'scope_protocol_v1.json').read_text());parent=verify_parent();write(E/'parent_verification_v1.json',parent);acq,pbps,receipts=load_cached();snapshot=acq['snapshot'];declared=protocol['declared_at'];targets=choose_scope(snapshot,declared);assert [g['id'] for g in targets]==protocol['primary_scope']['game_ids']
 asof=datetime.now(timezone.utc).isoformat();rows=[assess_game(snapshot,pbps,receipts,g,asof) for g in targets];n=len(rows);success=sum(r['inference_feasible'] for r in rows);statdate=model.day(targets[0]['startTimeUTC']) if targets else clock(asof).date().isoformat();matrix=team_history_matrix(snapshot,pbps,statdate);needed=sorted({gid for row in matrix for gid in row['required_prior_game_ids']});primary_required=sorted({gid for row in rows for gid in row['required_prior_game_ids']})
 future=[g for g in snapshot['games'] if g.get('gameType')==2 and clock(g['startTimeUTC'])>clock(declared)];slates=defaultdict(list)
 for g in future:slates[model.day(g['startTimeUTC'])].append(g)
 secondary=[]
 for day,slate in sorted(slates.items()):
  secondary.append({'utc_date':day,'future_schedule_games':len(slate),'home_provider_ids':sorted({g['homeTeam']['id'] for g in slate}),'away_provider_ids':sorted({g['awayTeam']['id'] for g in slate}),'in_primary_scope':sum(g['id'] in protocol['primary_scope']['game_ids'] for g in slate),'verification':'one pinned existing source snapshot only; not multiple-day capture or future-history inference'})
 result={'version':VERSION,'declaration_at':declared,'audit_as_of':asof,'audit_finished_at':datetime.now(timezone.utc).isoformat(),'observation_duration_seconds':(datetime.now(timezone.utc)-clock(declared)).total_seconds(),'source_snapshot_acquisition_time':acq['captured_at'],'source_snapshot_age_seconds':(clock(asof)-clock(acq['captured_at'])).total_seconds(),'primary_scope_definition':protocol['primary_scope']['definition'],'eligible_games':n,'inference_feasible_games':success,'inference_feasibility_fraction':success/n if n else None,'conditional_coverage_wilson95':wilson(success,n),'interval_note':'Descriptive binomial interval only; single pinned snapshot, repeated teams and lack of repeated operational days prevent a sustained95%availability claim.','excluded_from_declared_primary':0,'blocked_games':n-success,'blocked_reason_counts':dict(Counter(x['code'] for r in rows for x in r['blocked_reasons'])),'home_teams':sorted({r['home_team_id'] for r in rows}),'away_teams':sorted({r['away_team_id'] for r in rows}),'utah68_in_declared_scope':any(68 in [r['home_team_id'],r['away_team_id']] for r in rows),'all32_provider_ids_audited':len(matrix),'complete_prior_five_team_caches':sum(r['complete_five_game_cache'] for r in matrix),'all32_union_required_game_count':len(needed),'all32_union_available_cached_game_count':sum(gid in pbps for gid in needed),'all32_missing_game_count':sum(gid not in pbps for gid in needed),'primary_union_required_game_count':len(primary_required),'primary_union_available_cached_game_count':sum(gid in pbps for gid in primary_required),'new_current_source_requests':0,'new_current_source_observations':0,'old_phase2d_semantic_observations_preserved':41,'source_policy_status':'New scripted NHL data acquisition blocked pending express permission per Phase2E source-policy review; cached audit only.','source_rights_reference':'Phase2E policy agent review; authoritative source registry maintained separately.','new_operational_predictions':sum(r['raw_home_probability'] is not None for r in rows),'qualification_predictions':0,'automated_collectors_active':False,'shadow_active':False,'gate_B':False,'gate_B_blockers':['No approved automated NHL source usage/retention permission','Private durable storage/resource/monitoring activation gates independently require verification','No95%predeclared-scope input support in approved existing cache','No multiple-day continuous freshness, recovery or availability observations','Separate owner approval remains mandatory for NHL shadow activation'],'probability_note':'No new forecast forced when required source data or cutoffs fail; prior Phase2D forecast preserved as operational only.'}
 write(E/'game_coverage_v1.json',rows);write(E/'all32_history_matrix_v1.json',matrix);write(E/'future_slate_snapshot_v1.json',secondary);write(E/'scope_result_v1.json',result)
 print(json.dumps({k:v for k,v in result.items() if k not in ['primary_scope_definition','gate_B_blockers']},indent=2))
if __name__=='__main__':run()
