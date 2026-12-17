"""Bounded NHL parity/acquisition/inference study; manual, isolated and write-once."""
from pathlib import Path
from datetime import datetime,timedelta,timezone
from collections import defaultdict
import hashlib,json,time,resource,platform
import numpy as np
import pandas as pd
from scipy.stats import ks_2samp
from research.phase2b_20261216.core.acquisition import Fetcher
from research.phase2c_20261217.capture.collectors import record,persist
from .nhl_compatible import *
D=Path('/workspace/bp-phase2d-data/nhl');E=ROOT/'reports/bp_sports_2_0_phase2d/evidence/nhl'

def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x') as f:json.dump(jsonable(obj),f,indent=2,allow_nan=False);f.write('\n')

def archived_replay():
    out=E/'archived_parity_v2.json'
    if out.exists():raise FileExistsError(out)
    started=time.perf_counter();verify_current_identity_evidence();checks=verify_frozen();man=json.loads((ROOT/'reports/bp_sports_2_0_phase2b/evidence/nhl/prefix_2024_v1/dataset_manifest.json').read_text());targets=json.loads(Path('/workspace/bp-phase2b-data/nhl/prefix_2024_v1/targets.json').read_text());games=[];allrows=[];sq={}
    for entry in man['sources']:
        p=Path(entry['raw_path'])
        if sha(p)!=entry['payload_sha256']:raise Blocked('archived PBP hash mismatch')
        g=json.loads(p.read_text());exp=targets[str(g['id'])]
        if ordered_ids(g)!=ordered_ids(exp):raise Blocked('archived source identity mismatch')
        g['neutralSite']=bool(exp.get('neutralSite',False));values,rows,_,_,_=shot_summaries(g);sq.update(values);games.append(g);allrows.extend(rows)
    rows=pd.DataFrame(allrows).sort_values(['date','game_id','event_id']).reset_index(drop=True);saved=pd.read_parquet('/workspace/bp-phase2c-data/nhl/v4/shots.parquet').sort_values(['date','game_id','event_id']).reset_index(drop=True)
    keys=['game_id','event_id','team_id']
    if not rows[keys].equals(saved[keys]):raise Blocked('archived event row alignment mismatch')
    shoterr=float(np.max(np.abs(rows[SHOTCOLS].to_numpy()-saved[SHOTCOLS].to_numpy())))
    frame=chronological_features(games,sq).sort_values(['date','game_id']).reset_index(drop=True);old=pd.read_parquet('/workspace/bp-phase2c-data/nhl/v4/pregame.parquet').sort_values(['date','game_id']).reset_index(drop=True)
    if not frame[['game_id','home_team_id','away_team_id']].equals(old[['game_id','home_team_id','away_team_id']]):raise Blocked('archived team row order mismatch')
    if not np.allclose(frame[FEATURES],old[FEATURES],atol=1e-12,rtol=0,equal_nan=True):raise Blocked('historical-to-new builder feature parity mismatch')
    delta=(frame[FEATURES]-old[FEATURES]).abs().max().to_dict();pred=pd.read_csv(FROZEN/'team_predictions.csv').sort_values(['date','game_id']).reset_index(drop=True);replays={}
    for name in ['shot_quality','rating_control']:
        b=json.loads((FROZEN/(name+'_bundle.json')).read_text());p=frozen_game_probability(b,frame);err=float(np.max(np.abs(p-pred[name])));assert err<1e-12;replays[name]={'rows':len(p),'max_absolute_probability_error':err,'bundle_sha256':sha(FROZEN/(name+'_bundle.json'))}
    mask=rows.date.ge('2024-10-21');p=frozen_shot_probability(rows.loc[mask].to_dict('records'));savedshot=pd.read_parquet('/workspace/bp-phase2c-data/nhl/v4/shots_with_predictions.parquet').sort_values(['date','game_id','event_id']).reset_index(drop=True);err=float(np.max(np.abs(p-savedshot.loc[mask,'research_sq'])));assert err<1e-12
    result={'passed':shoterr==0 and max(delta.values())<1e-12,'recorded_at':datetime.now(timezone.utc).isoformat(),'frozen_checks':checks,'archived_games':len(games),'archived_shots':len(rows),'shot_feature_max_abs_error':shoterr,'feature_max_abs_errors':delta,'frozen_game_replay':replays,'frozen_shot_probability_max_abs_error':err,'feature_names':FEATURES,'shot_feature_names':SHOTCOLS,'units':{'distance':'feet, hypot(x-from-attacking-goal89,y)','angle':'degrees from goal-centre, abs(y)/max(abs(dx),.1)','sq_diff':'difference of five-game mean sums of frozen per-unblocked-attempt research goal probabilities','elo_diff':'delayed Elo(home-away+55home,0neutral)/400','rest_diff':'difference in min7,max0,prior schedule day gap minus1','goal_diff5':'difference of last5 goal margins shrunk by n+3','win_rate5':'difference of last5 (wins+1.5)/(n+3)'},'no_fit_or_weight_mutation':True,'seconds':time.perf_counter()-started}
    write(out,result);return result

class BudgetFetcher:
    def __init__(self):self.f=Fetcher(D/'http');self.receipts=[];self.requests=0;self.bytes=0
    def get(self,url,kind,max_bytes=1500000,redirect=False):
        if self.requests>=30:raise Blocked('bounded30-request budget exhausted')
        r=self.f.fetch(url,'phase2d:NHL:'+kind,access_allowed=True,min_interval=1,max_bytes=max_bytes,timeout=15,allowed_redirect_hosts=('api-web.nhle.com',) if redirect else ())
        self.requests+=int(not r.get('cache_hit',False));self.bytes+=r['bytes'] if not r.get('cache_hit',False) else 0
        if self.bytes>30000000:raise Blocked('30MB total budget exceeded')
        self.receipts.append(r);return json.loads(Path(r['path']).read_text()),r

def acquire_current():
    out=D/'acquisition_v2.json'
    if out.exists():return json.loads(out.read_text())
    f=BudgetFetcher();current,r=f.get('https://api-web.nhle.com/v1/schedule/now','schedule',redirect=True)
    future=[g for d in current['gameWeek'] for g in d['games'] if g.get('gameType')==2 and g.get('gameState') in {'FUT','PRE'} and g.get('gameScheduleState')=='OK']
    if not future:raise Blocked('no future current-week regular-season target')
    target=min(future,key=lambda g:(clock(g['startTimeUTC']),g['id']));validate_target(target,datetime.now(timezone.utc).isoformat());payloads=[current]
    begin=datetime.fromisoformat(current['regularSeasonStartDate']).date();end=clock(target['startTimeUTC']).date()
    days=(end-begin).days
    if days<0 or (days//7)+1+12>30:raise Blocked('full current-season calendar exceeds bounded research budget')
    for i in range(0,days+1,7):
        requested=(begin+timedelta(days=i)).isoformat();p,_=f.get('https://api-web.nhle.com/v1/schedule/'+requested,'schedule');payloads.append(p)
    snapshot=snapshot_schedule(payloads);by_id={g['id']:g for g in snapshot['games']};history=eligible_history_ids(snapshot,target);ids=sorted(set(sum(history.values(),[])));pbps={}
    for gid in ids:
        p,_=f.get(f'https://api-web.nhle.com/v1/gamecenter/{gid}/play-by-play','PBP',2500000);validate_completed_pbp(p,by_id[gid]);pbps[str(gid)]=p
    # Aggregate request count includes separately retained pilot requests; cache reuse avoids refetch.
    result={'captured_at':datetime.now(timezone.utc).isoformat(),'target':target,'source_receipts':f.receipts,'weekly_catalogues':len(payloads),'snapshot':snapshot,'pbps':pbps,'history_game_ids':{str(k):v for k,v in history.items()},'network_requests_this_stage':f.requests,'network_payload_bytes_this_stage':f.bytes,'raw_restricted_payloads_kept_local':True}
    write(out,result);write(E/'current_acquisition_v2.json',{k:v for k,v in result.items() if k not in ['snapshot','pbps','target']}|{'target_identity':{'game_id':target['id'],'home_team_id':target['homeTeam']['id'],'away_team_id':target['awayTeam']['id'],'start_time':target['startTimeUTC'],'neutral_site':target['neutralSite']},'regular_season_start':snapshot['official_season_start'],'calendar_dates':len(snapshot['calendar_dates']),'regular_schedule_games':len(snapshot['games']),'completed_regular_schedule_games':sum(g['gameState'] in FINALS for g in snapshot['games'])})
    return result

def store_current_observations(acq):
    rows=[];changes=0;unchanged=0;by_id={g['id']:g for g in acq['snapshot']['games']};receipts={str(json.loads(Path(r['path']).read_text()).get('id')):r for r in acq['source_receipts'] if '/play-by-play' in r['source_url']}
    for text,p in acq['pbps'].items():
        gid=int(text);rec=receipts[text];summaries,shots,probs,excluded,audit=shot_summaries(p,strict_schedule=by_id[gid]);records=[];h,a=ordered_ids(p)
        for team in [h,a]:
            s=[r for r in shots if r['team_id']==team]
            value={'provider_team_id':team,'game_id':gid,'scope':'completed unblocked attempts with both goalies, valid coordinates/orientation','eligible_attempts':len(s),'research_shot_quality_sum':summaries[(gid,team)],'estimator_sha256':sha(FROZEN/'shot_logistic_weights.json'),'distance_mean_feet':float(np.mean([x['distance'] for x in s])),'angle_mean_degrees':float(np.mean([x['angle'] for x in s]))}
            records.append(record('NHL','nhl:team:'+str(team),'completed_shot_quality_observation',value,event_id=str(gid),event_time=p['startTimeUTC'],kind='past_result',provider_id=str(team)))
        goalie=defaultdict(lambda:{'shots_on_goal_against':0,'goals_against':0,'defending_team_id':None})
        for e in p['plays']:
            if e.get('typeDescKey') not in {'goal','shot-on-goal'} or e.get('periodDescriptor',{}).get('periodType')=='SO':continue
            d=e.get('details',{});who=d.get('goalieInNetId');owner=d.get('eventOwnerTeamId')
            if type(who) is not int or owner not in [h,a]:continue
            row=goalie[who];row['shots_on_goal_against']+=1;row['goals_against']+=int(e['typeDescKey']=='goal');row['defending_team_id']=a if owner==h else h
        for who,v in goalie.items():records.append(record('NHL','nhl:player:'+str(who),'completed_goalie_observation',dict(v,player_id=who,game_id=gid,semantics='observed postgame performance, NOT pregame starter confirmation'),event_id=str(gid),event_time=p['startTimeUTC'],kind='past_result',provider_id=str(who)))
        for item in records:item.update(source_version=ADAPTER_VERSION,transformation_version=ADAPTER_VERSION)
        raw=Path(rec['path']).read_bytes();first=persist(raw,records,root=D/'store_v2',source_id='phase2d:NHL:completed-events',source_url=rec['source_url']);db=D/'store_v2/observations.sqlite';before=sha(db);second=persist(raw,records,root=D/'store_v2',source_id='phase2d:NHL:completed-events',source_url=rec['source_url']);assert second['changed_count']==0 and before==sha(db);changes+=first['changed_count'];unchanged+=second['changed_count'];rows.append({'game_id':gid,'records':len(records),'first_changes':first['changed_count'],'replay_changes':0,'unchanged_database_hash':True,'raw_sha256':rec['sha256'],'shot_exclusions':excluded,'required_field_audit':audit})
    result={'recorded_at':datetime.now(timezone.utc).isoformat(),'observations_added':changes,'unchanged_replay_events':unchanged,'games':rows,'store_path':str(D/'store_v2/observations.sqlite'),'store_sha256':sha(D/'store_v2/observations.sqlite'),'first_observed_clocks':'actual normalization capture times, not source event dates','publication_clocks':'unknown','target_goalie_announcements_observed':0,'pregame_starter_claim':False}
    write(E/'observations_v2.json',result);return result

def current_inference(acq):
    out=E/'operational_smoke_v2.json'
    if out.exists():raise FileExistsError(out)
    before=time.perf_counter();created=datetime.now(timezone.utc).isoformat();target=acq['target'];pbps={int(k):v for k,v in acq['pbps'].items()}
    common={'candidate_id':'nhl-phase2d-provider-compat-v1-shot_quality','frozen_parent_candidate_id':'nhl-phase2c-v4-shot_quality','adapter_version':ADAPTER_VERSION,'adapter_source_sha256':sha(Path(__file__).with_name('nhl_compatible.py')),'current_identity_manifest_sha256':IDENTITY_MANIFEST_SHA256,'candidate_bundle_path':str((FROZEN/'shot_quality_bundle.json').relative_to(ROOT)),'candidate_bundle_sha256':sha(FROZEN/'shot_quality_bundle.json'),'shot_estimator_sha256':sha(FROZEN/'shot_logistic_weights.json'),'control_bundle_sha256':sha(FROZEN/'rating_control_bundle.json'),'cohort_id':'phase2d-operational-smoke-not-qualification','qualification_prediction':False,'scheduled_game_id':target['id'],'target_start':target['startTimeUTC'],'target_selection':'earliest future official current-week regular game, fixed before predictions','actual_created_at':None,'frozen_model_weights_modified':False,'scheduling_enabled':False}
    try:
        frame,context=live_features(acq['snapshot'],pbps,target,acq['source_receipts'],created,pinned=target);begin=time.perf_counter();prob=frozen_game_probability(json.loads((FROZEN/'shot_quality_bundle.json').read_text()),frame)[0];control=frozen_game_probability(json.loads((FROZEN/'rating_control_bundle.json').read_text()),frame)[0];inference_seconds=time.perf_counter()-begin;actual=datetime.now(timezone.utc).isoformat();validate_target(target,actual,pinned=target)
        train=pd.read_parquet('/workspace/bp-phase2c-data/nhl/v4/pregame.parquet');train=train[train.date.lt('2024-11-09')];shifts={}
        for name in FEATURES:
            v=float(frame.iloc[0][name]);lo=float(train[name].min());hi=float(train[name].max());shifts[name]={'live':v,'training_min':lo,'training_max':hi,'outside_training_range':bool(v<lo or v>hi)}
        input_record={'target_game_id':target['id'],'target_start':target['startTimeUTC'],'feature_asof':created,'feature_calendar':context['calendar_policy'],'features':{c:float(frame.iloc[0][c]) for c in FEATURES},'source_receipts':[{'path':r['path'],'sha256':r['sha256'],'first_observed_time':r['first_observed_time'],'acquisition_time':r['acquisition_time'],'publication_time':r.get('publication_time')} for r in acq['source_receipts']],'model_bundle_sha256':common['candidate_bundle_sha256']}
        manifest_path=D/'operational_v2_input_manifest.json';write(manifest_path,input_record)
        common.update(status='generated_operational_test_only',actual_created_at=actual,feature_asof=created,prediction_cutoff=context['cutoff'],home_team_id=target['homeTeam']['id'],away_team_id=target['awayTeam']['id'],raw_home_probability=float(prob),raw_away_probability=float(1-prob),predicted_winner_team_id=target['homeTeam']['id'] if prob>=.5 else target['awayTeam']['id'],calibrated_probability=None,calibration_reason='Phase2C Platt failed and is not applied',research_control_home_probability=float(control),constant_baseline_home_probability=.5,matched_production_reference_probability=None,production_reference_reason='No same-cutoff production forecast captured in this operational study',input_manifest_path=str(manifest_path),input_manifest_sha256=sha(manifest_path),context=context,model_inputs=input_record['features'],training_range_comparison=shifts,inference_seconds=inference_seconds,total_feature_and_inference_seconds=time.perf_counter()-before,peak_process_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,input_validation_status='valid current source identities/full prior calendar/required PBP; publication unknown but observed before creation',missingness_status='all frozen required game inputs finite, no imputation invoked',probability_quality='finite raw probabilities; no prospective reliability or superiority established')
    except Exception as error:common.update(status='blocked',actual_created_at=datetime.now(timezone.utc).isoformat(),blocked_reason=str(error),error_type=type(error).__name__,total_feature_and_inference_seconds=time.perf_counter()-before)
    write(out,common);return common

def live_shift(acq):
    rows=[]
    for p in acq['pbps'].values():rows.extend(extract_shots(p)[0])
    live=pd.DataFrame(rows);old=pd.read_parquet('/workspace/bp-phase2c-data/nhl/v4/shots.parquet');train=old[old.date.lt('2024-10-20')];out=[]
    for c in SHOTCOLS:
        if c.startswith('type_'):v={'training_fraction':float(train[c].mean()),'current_fraction':float(live[c].mean())}
        else:v={'training_mean':float(train[c].mean()),'current_mean':float(live[c].mean()),'training_min':float(train[c].min()),'training_max':float(train[c].max()),'current_min':float(live[c].min()),'current_max':float(live[c].max()),'descriptive_ks_distance':float(ks_2samp(train[c],live[c]).statistic)}
        out.append({'feature':c,'current_missing_fraction':float(live[c].isna().mean()),**v})
    result={'historical_training_attempts':len(train),'current_sample_attempts':len(live),'current_completed_games':len(acq['pbps']),'features':out,'interpretation':'Descriptive small nonrandom recent-team sample versus2024 training prefix; differences do not establish drift significance or candidate superiority. Identical names/units/orientation/classification and frozenweights; no feature remapping or training.'}
    write(E/'current_distribution_v2.json',result);return result

def run():
    E.mkdir(parents=True,exist_ok=True);D.mkdir(parents=True,exist_ok=True)
    archived=archived_replay();acq=acquire_current();obs=store_current_observations(acq);smoke=current_inference(acq);shift=live_shift(acq)
    summary={'archived_parity_passed':archived['passed'],'current_required_event_fields_available':True,'current_completed_pbp_games':len(acq['pbps']),'current_schedule_catalogues':acq['weekly_catalogues'],'captured_observations':obs['observations_added'],'operational_status':smoke['status'],'probabilities':{k:smoke.get(k) for k in ['raw_home_probability','research_control_home_probability']},'requests_this_stage':acq['network_requests_this_stage'],'bytes_this_stage':acq['network_payload_bytes_this_stage'],'gate_b':False,'gate_b_blockers':['Ongoing/commercial provider rights unresolved; approved unattended storage/scope/SLO absent','Finite manual current-source acquisition is not continuous freshness or reliability verification','Historical missing-data imputation not a validated live fallback; strict blocks reduce unknown coverage','Current-season cohort/distribution and raw calibration behavior lack prospective evidence; no new calibration substituted','Owner approval for shadow activation has not been granted'],'no_retraining':True,'shadow_enabled':False,'collection_schedules_enabled':False}
    write(E/'summary_v2.json',summary);print(json.dumps(summary,indent=2))
if __name__=='__main__':run()
