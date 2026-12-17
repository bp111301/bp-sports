"""Read-only research performance summaries. No capture, grading or activation writes.

UTC windows use the expected prediction cutoff, not the time a result was read.
Only due registered games enter coverage; not-yet-due games remain explicitly pending.
"""
from __future__ import annotations
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
import argparse,csv,hashlib,json,math,random

SCHEMA='phase2d-monitoring-v2'

def utc(value):
    if not isinstance(value,str):raise ValueError('timestamp required')
    t=datetime.fromisoformat(value.replace('Z','+00:00'))
    if t.utcoffset() is None:raise ValueError('aware timestamp required')
    return t.astimezone(timezone.utc)

def iso(t):return t.isoformat()
def identity(row):return str(row.get('home_id')),str(row.get('away_id'))
def model(row):return str(row.get('model_id')),str(row.get('model_version'))
def valid_probability(p):return isinstance(p,(int,float)) and not isinstance(p,bool) and math.isfinite(p) and 0<=p<=1

def wilson(wins,n):
    if not n:return None
    z=1.959963984540054;d=1+z*z/n;p=wins/n
    mid=(p+z*z/(2*n))/d;radius=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [max(0.,mid-radius),min(1.,mid+radius)]

def probability_metrics(rows,field='p_home'):
    """Rows are (prediction, final grade); mathematical infinite losses stay visible."""
    values=[]
    for pred,grade in rows:
        p=pred.get(field)
        if not valid_probability(p):continue
        y=int(grade['home_score']>grade['away_score']);values.append((float(p),y))
    n=len(values);wins=sum((p>=.5)==bool(y) for p,y in values)
    reliability=[];confidence=[];ece=0.
    for i in range(10):
        lo=i/10;hi=(i+1)/10;v=[(p,y) for p,y in values if lo<=p and (p<hi or i==9 and p<=1)]
        if v:
            mean=sum(p for p,_ in v)/len(v);rate=sum(y for _,y in v)/len(v);ece+=len(v)*abs(mean-rate)
            reliability.append({'lower':lo,'upper':hi,'n':len(v),'mean_home_probability':mean,'home_win_rate':rate,'home_win_rate_wilson95':wilson(sum(y for _,y in v),len(v))})
    for i in range(5):
        lo=.5+i/10;hi=.6+i/10;v=[(max(p,1-p),int((p>=.5)==bool(y))) for p,y in values if lo<=max(p,1-p) and (max(p,1-p)<hi or i==4 and max(p,1-p)<=1)]
        if v:confidence.append({'lower':lo,'upper':min(1.,hi),'n':len(v),'mean_confidence':sum(p for p,_ in v)/len(v),'accuracy':sum(y for _,y in v)/len(v)})
    losses=[];infinite=0
    for p,y in values:
        q=p if y else 1-p
        if q==0:infinite+=1
        else:losses.append(-math.log(q))
    return {'n':n,'wins':wins,'losses':n-wins,'accuracy':wins/n if n else None,'accuracy_wilson95':wilson(wins,n),'brier':sum((p-y)**2 for p,y in values)/n if n else None,'log_loss':sum(losses)/n if n and not infinite else None,'infinite_log_loss_count':infinite,'ece_probability_10_bins':ece/n if n else None,'reliability':reliability,'confidence_buckets':confidence,'uncertainty_note':'Wilson intervals are descriptive conditional binomial intervals; repeated teams/time dependence is not corrected.'}

def paired_metrics(rows,seed=20261217,draws=500):
    """Rows: candidate, same-game/same-cutoff control, grade; bootstrap UTC weeks."""
    diffs=[]
    for a,b,g in rows:
        y=int(g['home_score']>g['away_score']);pa=a['p_home'];pb=b['p_home']
        diffs.append({'week':utc(a['cutoff_at']).strftime('%G-%V'),'accuracy':int((pa>=.5)==bool(y))-int((pb>=.5)==bool(y)),'brier':(pa-y)**2-(pb-y)**2,'helpful':int((pa>=.5)==bool(y) and (pb>=.5)!=bool(y)),'harmful':int((pb>=.5)==bool(y) and (pa>=.5)!=bool(y))})
    n=len(diffs);groups=defaultdict(list)
    for d in diffs:groups[d['week']].append(d)
    ci=None
    if groups:
        rng=random.Random(seed);weeks=list(groups);acc=[];brier=[]
        for _ in range(draws):
            sample=[d for w in rng.choices(weeks,k=len(weeks)) for d in groups[w]]
            acc.append(sum(d['accuracy'] for d in sample)/len(sample));brier.append(sum(d['brier'] for d in sample)/len(sample))
        def quant(v,q):
            v=sorted(v);x=(len(v)-1)*q;lo=int(x);hi=min(lo+1,len(v)-1);return v[lo]+(x-lo)*(v[hi]-v[lo])
        ci={'accuracy_delta':[quant(acc,.025),quant(acc,.975)],'brier_delta':[quant(brier,.025),quant(brier,.975)]}
    return {'n':n,'helpful_flips':sum(d['helpful'] for d in diffs),'harmful_flips':sum(d['harmful'] for d in diffs),'accuracy_delta':sum(d['accuracy'] for d in diffs)/n if n else None,'brier_delta':sum(d['brier'] for d in diffs)/n if n else None,'paired_95ci':ci,'week_clusters':len(groups),'few_cluster_warning':len(groups)<10,'method':f'{draws} paired UTC-week block bootstrap draws; descriptive only; few clusters, repeated teams and multiple interim looks limit inference','candidate':probability_metrics([(a,g) for a,_,g in rows]),'control':probability_metrics([(b,g) for _,b,g in rows])}

def _latest(rows,time_field,as_of,key):
    out={}
    for order,row in enumerate(rows):
        at=utc(row[time_field])
        if at>as_of:continue
        k=key(row)
        if k not in out or (at,order)>out[k][0]:out[k]=((at,order),row)
    return {k:v[1] for k,v in out.items()}

def build_report(snapshot,cohort_id,as_of,control_cohort_id=None,*,cutoff_minutes_before_start=60,minimum_sample=1000,bootstrap_draws=500,max_control_creation_gap_seconds=300):
    """Export interface for fixture/operational-testing cohorts; never calls a model.

    A report cannot grant approval. Actual qualification requires a separately locked
    protocol; the minimum_sample default is a preliminary label, not a power claim.
    """
    now=utc(as_of);cohorts={r['cohort_id']:r for r in snapshot.get('cohorts',[]) if utc(r['created_at'])<=now}
    if cohort_id not in cohorts:raise ValueError('unknown cohort at report cutoff')
    cohort=cohorts[cohort_id]
    if control_cohort_id is not None:
        if control_cohort_id not in cohorts:raise ValueError('unknown control cohort')
        if cohorts[control_cohort_id].get('sport')!=cohort.get('sport'):raise ValueError('control sport mismatch')
        if cohorts[control_cohort_id].get('classification')!=cohort.get('classification'):raise ValueError('cannot mix fixture and actual records')
    if cutoff_minutes_before_start<0:raise ValueError('negative cutoff interval')
    if bootstrap_draws<1 or minimum_sample<1:raise ValueError('positive reporting/uncertainty limits required')
    if not isinstance(max_control_creation_gap_seconds,(int,float)) or isinstance(max_control_creation_gap_seconds,bool) or not math.isfinite(max_control_creation_gap_seconds) or max_control_creation_gap_seconds<0:raise ValueError('finite nonnegative control creation gap required')
    schedules=_latest(snapshot.get('schedules',[]),'observed_at',now,lambda r:r['game_id'])
    grades=_latest(snapshot.get('grades',[]),'graded_at',now,lambda r:r['game_id'])
    eligible={r['game_id']:r for r in snapshot.get('eligible_games',[]) if r['cohort_id']==cohort_id and utc(r['eligible_at'])<=now}
    due={};pending=[];unknown=[]
    for gid,r in eligible.items():
        schedule=schedules.get(gid)
        if r.get('expected_cutoff_at'):cutoff=utc(r['expected_cutoff_at'])
        elif schedule and schedule.get('scheduled_start'):cutoff=utc(schedule['scheduled_start'])-timedelta(minutes=cutoff_minutes_before_start)
        else:cutoff=utc(r['eligible_at']);unknown.append(gid)
        if cutoff<=now:due[gid]=cutoff
        else:pending.append(gid)
    valid={};invalid=[];ids=set()
    for pred in snapshot.get('predictions',[]):
        if pred['cohort_id'] not in [cohort_id,control_cohort_id] or utc(pred['created_at'])>now:continue
        pid=pred['prediction_id']
        if pid in ids:raise ValueError('duplicate prediction identifier in snapshot')
        ids.add(pid);reason=None;s=schedules.get(pred['game_id'])
        c=cohorts[pred['cohort_id']]
        if pred.get('classification')!=c.get('classification'):reason='cohort_classification_mismatch'
        elif model(pred)!=(str(c['model_id']),str(c['model_version'])):reason='cohort_model_mismatch'
        elif pred.get('model_artifact_sha256')!=c.get('model_artifact_sha256'):reason='model_artifact_mismatch'
        elif not s or s.get('identity_status')!='verified' or identity(pred)!=identity(s):reason='schedule_identity_mismatch_or_unknown'
        elif pred.get('input_validation_status')!='verified':reason='unverified_inputs'
        elif pred.get('missingness_status') not in ['complete','validated_fallback']:reason='unsupported_missingness'
        elif not(valid_probability(pred.get('p_home')) and valid_probability(pred.get('p_away'))) or abs(pred['p_home']+pred['p_away']-1)>1e-10:reason='invalid_probability'
        else:
            created=utc(pred['created_at']);cutoff=utc(pred['cutoff_at']);starts=[utc(pred['scheduled_start']),utc(s['scheduled_start'])]
            if s.get('actual_start'):starts.append(utc(s['actual_start']))
            if not created<=cutoff<min(starts):reason='invalid_prediction_cutoff'
            elif any(utc(o[key])>created for o in pred.get('source_observations',[]) if isinstance(o,dict) for key in ['first_observed_at','first_observed_time','acquisition_at','acquisition_time','publication_at','publication_time','revision_at','revision_time'] if o.get(key) is not None):reason='future_source_observation'
        if reason:invalid.append({'prediction_id':pid,'game_id':pred['game_id'],'reason':reason});continue
        valid[pid]=pred
    by_game=defaultdict(list);control_map={};control_ambiguity=set()
    for p in valid.values():
        if p['cohort_id']==cohort_id and p['game_id'] in due:by_game[p['game_id']].append(p)
        elif p['cohort_id']==control_cohort_id:
            key=(p['game_id'],identity(p),iso(utc(p['cutoff_at'])))
            if key in control_map:control_ambiguity.add(key)
            control_map[key]=p
    blocks=[r for r in snapshot.get('blocks',[]) if r['cohort_id']==cohort_id and r['game_id'] in due and utc(r['created_at'])<=now]
    def aggregate(gids):
        gids=set(gids);initial=[];closing=[];paired_initial=[];paired_closing=[];unmatched=defaultdict(int);helpful=harmful=0;receipt_ages=[];feature_ages=[];freshness_unknown=0;graded_corrections=0
        for gid in gids:
            preds=sorted(by_game.get(gid,[]),key=lambda p:(utc(p['created_at']),p.get('revision',0),p['prediction_id']))
            if not preds:continue
            first,last=preds[0],preds[-1]
            if first.get('revision')!=0:unmatched['missing_original_prediction']+=1;continue
            for p in [last]:
                for obs in p.get('source_observations',[]):
                    if not isinstance(obs,dict):freshness_unknown+=1;continue
                    if obs.get('first_observed_at'):receipt_ages.append((utc(p['created_at'])-utc(obs['first_observed_at'])).total_seconds())
                    if obs.get('effective_at') or obs.get('feature_event_at'):feature_ages.append((utc(p['created_at'])-utc(obs.get('effective_at') or obs['feature_event_at'])).total_seconds())
                    else:freshness_unknown+=1
            grade=grades.get(gid)
            if not grade:continue
            if grade.get('status')!='final':unmatched['nonfinal_result']+=1;continue
            if identity(grade)!=identity(first):unmatched['grade_identity_mismatch']+=1;continue
            if any(isinstance(grade.get(k),bool) or not isinstance(grade.get(k),int) or grade[k]<0 for k in ['home_score','away_score']) or grade['home_score']==grade['away_score']:unmatched['unresolved_or_tied_final']+=1;continue
            if grade.get('previous_grade_id'):graded_corrections+=1
            initial.append((first,grade));closing.append((last,grade));y=grade['home_score']>grade['away_score'];fi=(first['p_home']>=.5)==y;cl=(last['p_home']>=.5)==y
            helpful+=int(cl and not fi);harmful+=int(fi and not cl)
            for p,target in [(first,paired_initial),(last,paired_closing)]:
                key=(gid,identity(p),iso(utc(p['cutoff_at'])))
                if control_cohort_id is None:unmatched['control_not_configured']+=1
                elif key in control_ambiguity:unmatched['ambiguous_control_at_cutoff']+=1
                elif key not in control_map:unmatched['same_cutoff_control_unavailable']+=1
                elif abs((utc(p['created_at'])-utc(control_map[key]['created_at'])).total_seconds())>max_control_creation_gap_seconds:unmatched['control_creation_time_not_comparable']+=1
                else:target.append((p,control_map[key],grade))
        predicted={g for g in gids if by_game.get(g)};block_games={b['game_id'] for b in blocks if b['game_id'] in gids};currently_blocked=block_games-predicted;these_blocks=[b for b in blocks if b['game_id'] in gids]
        def age_summary(v):return {'n':len(v),'max_seconds':max(v) if v else None,'mean_seconds':sum(v)/len(v) if v else None}
        return {'eligible_games':len(gids),'predicted_games':len(predicted),'prediction_records_created':sum(len(by_game.get(g,[])) for g in gids),'blocked_games':len(currently_blocked),'ever_blocked_games':len(block_games),'missing_games':len(gids-predicted-block_games),'coverage':len(predicted)/len(gids) if gids else None,'graded_games':len(initial),'initial':probability_metrics(initial),'closing':probability_metrics(closing),'calibrated_initial_subset':probability_metrics(initial,'calibrated_p_home'),'calibrated_closing_subset':probability_metrics(closing,'calibrated_p_home'),'initial_vs_closing':{'helpful_flips':helpful,'harmful_flips':harmful},'paired_initial':paired_metrics(paired_initial,draws=bootstrap_draws),'paired_closing':paired_metrics(paired_closing,draws=bootstrap_draws),'unmatched_or_ungraded_reasons':dict(unmatched),'official_correction_games':graded_corrections,'receipt_age':age_summary(receipt_ages),'feature_age':age_summary(feature_ages),'feature_freshness_unknown_observations':freshness_unknown,'inference_failures':sum(b.get('details',{}).get('failure_class')=='inference' for b in these_blocks),'source_failures':sum(b.get('details',{}).get('failure_class')=='source' for b in these_blocks),'preliminary':len(initial)<minimum_sample,'preliminary_threshold_note':f'{minimum_sample} is a reporting label only, not an independent qualification power requirement.'}
    cumulative=aggregate(due)
    daily=defaultdict(list);weekly=defaultdict(list)
    for gid,t in due.items():daily[t.date().isoformat()].append(gid);weekly[t.strftime('%G-W%V')].append(gid)
    return {'schema_version':SCHEMA,'generated_at':iso(datetime.now(timezone.utc)),'as_of':iso(now),'cohort_id':cohort_id,'model_id':cohort['model_id'],'model_version':cohort['model_version'],'sport':cohort['sport'],'classification':cohort.get('classification'),'activation_approved':bool(cohort.get('activation_approved',False)),'control_cohort_id':control_cohort_id,'max_control_creation_gap_seconds':max_control_creation_gap_seconds,'registered_eligible_games':len(eligible),'not_yet_due_games':len(pending),'unknown_schedule_games':unknown,'invalid_prediction_records':invalid,'window_policy':'UTC expected prediction cutoff; registered future games stay pending until due; unknown schedule stays visible in denominator','cumulative':cumulative,'daily':[{'period':k,**aggregate(v)} for k,v in sorted(daily.items())],'weekly':[{'period':k,**aggregate(v)} for k,v in sorted(weekly.items())],'rolling_7_days':aggregate(g for g,t in due.items() if t>=now-timedelta(days=7)),'rolling_30_days':aggregate(g for g,t in due.items() if t>=now-timedelta(days=30)),'qualification_claim':False,'public_accuracy_totals_changed':False,'statistical_note':'Preliminary operational summaries, not a sequentially valid stopping rule or production qualification. Missing/blocked cases remain in eligible denominators; paired controls require exact ordered identities, normalized cutoff timestamps and actual creation times within the declared maximum separation.'}

def write_report(report,output_dir):
    """Versioned publication only; report generation never mutates the input registry."""
    out=Path(output_dir);out.mkdir(parents=True,exist_ok=False)
    with (out/'report.json').open('x') as f:json.dump(report,f,indent=2,allow_nan=False);f.write('\n')
    fields=['view','period','eligible_games','predicted_games','blocked_games','missing_games','coverage','graded_games','wins','losses','accuracy','brier','log_loss','preliminary']
    with (out/'summary.csv').open('x',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
        views=[('cumulative','',report['cumulative']),('rolling_7_days','',report['rolling_7_days']),('rolling_30_days','',report['rolling_30_days'])]+[('daily',r['period'],r) for r in report['daily']]+[('weekly',r['period'],r) for r in report['weekly']]
        for view,period,r in views:
            row={k:r.get(k) for k in fields};row.update(view=view,period=period);row.update({k:r['closing'][k] for k in ['wins','losses','accuracy','brier','log_loss']});writer.writerow(row)
    return {'json_sha256':hashlib.sha256((out/'report.json').read_bytes()).hexdigest(),'csv_sha256':hashlib.sha256((out/'summary.csv').read_bytes()).hexdigest()}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--cohort',required=True);p.add_argument('--control-cohort');p.add_argument('--as-of',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    snapshot=json.loads(a.snapshot.read_text());r=build_report(snapshot,a.cohort,a.as_of,a.control_cohort);print(json.dumps(write_report(r,a.output),indent=2))
if __name__=='__main__':main()
