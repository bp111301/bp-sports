"""Finite CBB development experiments. No production imports/writes or scheduled activation."""
from pathlib import Path
from collections import defaultdict
import json,hashlib,time,math,copy,datetime
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

ROOT=Path(__file__).resolve().parents[2]
EV=ROOT/'reports/bp_sports_2_0_phase2c/evidence/cbb'
SOURCE=Path('/workspace/bp-phase2b-data/cbb/fullseason_v2/team_boxes_validated.parquet')
MODELS={'elo':['elo_diff'],'efficiency':['off_diff','def_diff','history_diff','history_min'], 'opponent_adjusted':['adj_off_diff','adj_def_diff','history_diff','history_min'], 'no_shrink':['raw_adj_off_diff','raw_adj_def_diff','history_diff','history_min'], 'four_factors':['off_diff','def_diff','efg_diff','tov_diff','oreb_diff','ftr_diff','history_diff','history_min']}

def write_json(path,obj):
    with path.open('x') as f:json.dump(obj,f,indent=2,allow_nan=False);f.write('\n')
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def sigmoid(x):return 1/(1+np.exp(-np.clip(np.asarray(x),-35,35)))
def logit(p):p=np.clip(p,1e-8,1-1e-8);return np.log(p/(1-p))
def init():return dict(elo=1500.,n=0,off_pts=0.,def_pts=0.,off_poss=0.,def_poss=0.,adj_off_pts=0.,adj_def_pts=0.,fga=0.,fgm=0.,fg3m=0.,tov=0.,oreb=0.,opp_dreb=0.,fta=0.)
def num(r,k):
    x=r.get(k)
    try:return float(x) if math.isfinite(float(x)) and float(x)>=0 else None
    except (TypeError,ValueError):return None
def possessions(r):
    vals=[num(r,k) for k in ['field_goals_attempted','offensive_rebounds','turnovers','free_throws_attempted']]
    if None in vals:return None
    p=vals[0]-vals[1]+vals[2]+.475*vals[3]
    return p if p>0 else None

def team_features(s):
    def ratio(n,d,default=np.nan):return n/d if d>0 else default
    def eff(n,d,prior=500):return (n+100*prior)/(d+prior) if d+prior>0 else 100.
    return {'elo':s['elo'],'off':eff(100*s['off_pts'],s['off_poss']), 'def':eff(100*s['def_pts'],s['def_poss']), 'adj_off':eff(s['adj_off_pts'],s['off_poss']), 'adj_def':eff(s['adj_def_pts'],s['def_poss']), 'raw_adj_off':eff(s['adj_off_pts'],s['off_poss'],0), 'raw_adj_def':eff(s['adj_def_pts'],s['def_poss'],0), 'efg':ratio(s['fgm']+.5*s['fg3m'],s['fga']), 'tov':ratio(s['tov'],s['off_poss']), 'oreb':ratio(s['oreb'],s['oreb']+s['opp_dreb']), 'ftr':ratio(s['fta'],s['fga']), 'n':s['n']}

def prepare(frame):
    from research.phase2b_20261216.cbb.fullseason import validate_pairs
    d=frame.copy()
    if d.duplicated(['game_id','team_id']).any():raise ValueError('Duplicate game/team')
    if d[['game_id','team_id','opponent_team_id','game_date_time']].isna().any().any():raise ValueError('Missing identity/clock')
    if any(pd.Timestamp(x).tzinfo is None for x in d.game_date_time):raise ValueError('Naive clock')
    validate_pairs(d)
    d['utc']=pd.to_datetime(d.game_date_time,utc=True);d['day']=d.utc.dt.normalize()
    if d.season.nunique()!=1:raise ValueError('Run one declared season per state')
    return d.sort_values(['day','game_id','team_home_away'])

def build_features(frame,return_state=False):
    d=prepare(frame);states=defaultdict(init);pending=[];rows=[]
    for day,dayframe in d.groupby('day',sort=True):
        # The prior UTC day is also embargoed: every source game is >=24h old at cutoff.
        ready=[p for p in pending if p[0]<day-pd.Timedelta(days=1)]
        pending=[p for p in pending if p[0]>=day-pd.Timedelta(days=1)]
        for _,games in ready:
            updates=[]
            for pair in games:
                a,b=pair
                sa,sb=states[str(a['team_id'])],states[str(b['team_id'])]
                fa,fb=team_features(sa),team_features(sb)
                for r,opp,s,f,of in [(a,b,sa,fa,fb),(b,a,sb,fb,fa)]:
                    p,q=possessions(r),possessions(opp)
                    predicted=sigmoid((f['elo']-of['elo']+(50 if r['team_home_away']=='home' else -50))*math.log(10)/400).item()
                    updates.append((s,r,opp,p,q,of,20*(int(r['team_score']>opp['team_score'])-predicted)))
            for s,r,opp,p,q,of,de in updates:
                s['elo']+=de;s['n']+=1
                if p is not None:
                    s['off_pts']+=float(r['team_score']);s['off_poss']+=p
                    s['adj_off_pts']+=(100*float(r['team_score'])/p-(of['def']-100))*p
                if q is not None:
                    s['def_pts']+=float(opp['team_score']);s['def_poss']+=q
                    s['adj_def_pts']+=(100*float(opp['team_score'])/q-(of['off']-100))*q
                # Count denominators are accumulated only when every paired factor count is valid.
                names={'fga':'field_goals_attempted','fgm':'field_goals_made','fg3m':'three_point_field_goals_made','tov':'turnovers','oreb':'offensive_rebounds','fta':'free_throws_attempted'}
                vals={k:num(r,v) for k,v in names.items()};vals['opp_dreb']=num(opp,'defensive_rebounds')
                if all(x is not None for x in vals.values()):
                    for k,v in vals.items():s[k]+=v
        games=[]
        for gid,g in dayframe.groupby('game_id',sort=True):
            h=g[g.team_home_away=='home'].iloc[0].to_dict();a=g[g.team_home_away=='away'].iloc[0].to_dict()
            hf,af=team_features(states[str(h['team_id'])]),team_features(states[str(a['team_id'])])
            out={'game_id':str(gid),'home_id':str(h['team_id']),'away_id':str(a['team_id']),'cutoff':day.isoformat(),'event_time':h['utc'].isoformat(),'season':int(h['season']),'season_type':int(h['season_type']),'y':int(h['team_score']>a['team_score']),'home_prior_games':hf['n'],'away_prior_games':af['n'],'history_min':min(hf['n'],af['n']),'history_diff':hf['n']-af['n'],'venue_class':'unknown','provider_neutral':None}
            for k in ['elo','off','def','adj_off','adj_def','raw_adj_off','raw_adj_def','efg','tov','oreb','ftr']:out[k+'_diff']=hf[k]-af[k]
            rows.append(out);games.append((h,a))
        pending.append((day,games))
    out=pd.DataFrame(rows)
    return (out,dict(states),pending) if return_state else out

def metrics(y,p):
    y=np.asarray(y);p=np.asarray(p);pred=p>=.5;n=len(y)
    if not n:return {'n':0}
    ece=0.;buckets=[]
    for lo in np.arange(0,1,.1):
        ix=(p>=lo)&(p<lo+.1 if lo<.9 else p<=1)
        if ix.any():
            rate=float(y[ix].mean());pm=float(p[ix].mean());ece+=ix.mean()*abs(rate-pm);buckets.append({'lo':round(float(lo),1),'n':int(ix.sum()),'mean_p':pm,'home_win_rate':rate})
    confidence=np.maximum(p,1-p);correct=(pred==y)
    cb=[]
    for lo,hi in [(.5,.6),(.6,.7),(.7,.8),(.8,.9),(.9,1.00001)]:
        ix=(confidence>=lo)&(confidence<hi)
        if ix.any():cb.append({'lo':lo,'n':int(ix.sum()),'mean_confidence':float(confidence[ix].mean()),'accuracy':float(correct[ix].mean())})
    slope=intercept=None
    if len(np.unique(y))==2:
        c=LogisticRegression(C=1e6,max_iter=1000).fit(logit(p).reshape(-1,1),y);slope=float(c.coef_[0,0]);intercept=float(c.intercept_[0])
    return {'n':n,'wins':int(correct.sum()),'losses':int((~correct).sum()),'accuracy':float(correct.mean()),'brier':float(np.mean((p-y)**2)),'log_loss':float(-np.mean(y*np.log(np.clip(p,1e-12,1))+(1-y)*np.log(np.clip(1-p,1e-12,1)))),'ece':float(ece),'calibration_slope':slope,'calibration_intercept':intercept,'reliability':buckets,'confidence_buckets':cb,'min_p':float(p.min()),'max_p':float(p.max())}

def paired(y,p,b,dates,draws=1000):
    y=np.asarray(y);p=np.asarray(p);b=np.asarray(b)
    dates=pd.DatetimeIndex(pd.to_datetime(dates,utc=True));week=dates.strftime('%G-%V');blocks=[np.flatnonzero(week==w) for w in sorted(set(week))];rng=np.random.default_rng(251217)
    point=np.array([np.mean((p>=.5)==y)-np.mean((b>=.5)==y),np.mean((p-y)**2-(b-y)**2),np.mean(-(y*np.log(np.clip(p,1e-12,1))+(1-y)*np.log(np.clip(1-p,1e-12,1)))+(y*np.log(np.clip(b,1e-12,1))+(1-y)*np.log(np.clip(1-b,1e-12,1))))])
    acc=((p>=.5)==y).astype(float)-((b>=.5)==y).astype(float);bs=(p-y)**2-(b-y)**2;ll=-(y*np.log(np.clip(p,1e-12,1))+(1-y)*np.log(np.clip(1-p,1e-12,1)))+(y*np.log(np.clip(b,1e-12,1))+(1-y)*np.log(np.clip(1-b,1e-12,1)))
    samples=[]
    for _ in range(draws):
        ix=np.concatenate([blocks[j] for j in rng.integers(0,len(blocks),len(blocks))]);samples.append([acc[ix].mean(),bs[ix].mean(),ll[ix].mean()])
    a=np.asarray(samples);return {'accuracy_delta':float(point[0]),'brier_delta':float(point[1]),'log_loss_delta':float(point[2]),'accuracy_delta_ci95':np.quantile(a[:,0],[.025,.975]).tolist(),'brier_delta_ci95':np.quantile(a[:,1],[.025,.975]).tolist(),'log_loss_delta_ci95':np.quantile(a[:,2],[.025,.975]).tolist(),'bootstrap':'1000 paired UTC-week-block draws, unadjusted exploratory intervals','weeks':len(blocks),'winner_discordance':float(np.mean((p>=.5)!=(b>=.5)))}

def fit_model(X,y):
    return make_pipeline(SimpleImputer(strategy='median',add_indicator=True,keep_empty_features=True),StandardScaler(),LogisticRegression(C=1,max_iter=1000,random_state=251217)).fit(X,y)
def serialize(model,cols):
    im,sc,lr=model.steps[0][1],model.steps[1][1],model.steps[2][1]
    return {'columns':cols,'imputer_statistics':im.statistics_.tolist(),'missing_indicator_features':im.indicator_.features_.tolist(),'scaler_mean':sc.mean_.tolist(),'scaler_scale':sc.scale_.tolist(),'logistic_coefficients':lr.coef_[0].tolist(),'logistic_intercept':float(lr.intercept_[0]),'class_order':lr.classes_.tolist()}

def guarded_predict(model,X,*,identity_valid,source_available,source_age_hours,max_age_hours=72):
    """Fail closed on provenance failure; missing natural team history is a different state."""
    if identity_valid is not True:return {'status':'blocked','reason':'invalid_or_unverified_identity','probabilities':None}
    if source_available is not True:return {'status':'blocked','reason':'required_source_unavailable','probabilities':None}
    if source_age_hours is None or not math.isfinite(float(source_age_hours)) or source_age_hours<0:return {'status':'blocked','reason':'freshness_unknown','probabilities':None}
    if source_age_hours>max_age_hours:return {'status':'blocked','reason':'required_source_stale','probabilities':None}
    return {'status':'research_prediction','probabilities':model.predict_proba(X)[:,1].tolist(),'reason':None}

def run():
    out=EV/'v2';out.mkdir(exist_ok=False)
    manifest=json.loads((ROOT/'reports/bp_sports_2_0_phase2b/evidence/cbb/fullseason_v2_manifest.json').read_text());expected=next(x['sha256'] for x in manifest if x['path']==str(SOURCE));assert digest(SOURCE)==expected
    started=time.perf_counter();data=pd.read_parquet(SOURCE);features,states,pending=build_features(data,True);build_s=time.perf_counter()-started
    dates=pd.to_datetime(features.cutoff,utc=True);tr=dates<pd.Timestamp('2024-01-01',tz='UTC');cal=(dates>=pd.Timestamp('2024-01-01',tz='UTC'))&(dates<pd.Timestamp('2024-02-01',tz='UTC'));ev=dates>=pd.Timestamp('2024-02-01',tz='UTC')
    assert tr.any() and cal.any() and ev.any() and not (tr&cal|cal&ev|tr&ev).any()
    # No original quarantined incident is cleared or used implicitly.
    quarantine={'401920567','401929280'};assert not set(features.game_id)&quarantine
    preds=features.loc[ev,['game_id','home_id','away_id','cutoff','season_type','history_min','elo_diff','y']].copy();models={};results={};cal_brier={};timing={}
    for name,cols in MODELS.items():
        t=time.perf_counter();m=fit_model(features.loc[tr,cols],features.loc[tr,'y']);fit_s=time.perf_counter()-t
        t=time.perf_counter();p=m.predict_proba(features.loc[ev,cols])[:,1];infer=time.perf_counter()-t
        pc=m.predict_proba(features.loc[cal,cols])[:,1];pl=LogisticRegression(C=1,max_iter=1000).fit(logit(pc).reshape(-1,1),features.loc[cal,'y']);cp=pl.predict_proba(logit(p).reshape(-1,1))[:,1]
        preds[name]=p;preds[name+'_calibrated']=cp;models[name]=m
        results[name]={'raw':metrics(preds.y,p),'calibrated':metrics(preds.y,cp),'calibration_raw':metrics(features.loc[cal,'y'],pc),'fit_seconds':fit_s,'batch_inference_seconds':infer,'inference_ms_per_game':infer/len(p)*1000}
        cal_brier[name]=float(np.mean((pc-features.loc[cal,'y'].to_numpy())**2));timing[name]={'fit_seconds':fit_s,'batch_inference_seconds':infer}
        spec=serialize(m,cols);spec.update({'version':'cbb-2c-'+name+'-v1','protocol_sha256':digest(EV/'protocol_v1.json'),'source_sha256':expected,'training_last_cutoff':features.loc[tr,'cutoff'].max(),'calibration_first_cutoff':features.loc[cal,'cutoff'].min(),'calibration_last_cutoff':features.loc[cal,'cutoff'].max(),'platt_coefficient':float(pl.coef_[0,0]),'platt_intercept':float(pl.intercept_[0]),'nominal_home_intercept_not_verified_venue':True})
        write_json(out/(name+'_frozen_spec.json'),spec)
    selected=min(cal_brier,key=cal_brier.get)
    comparisons={name:{'vs_elo':paired(preds.y,preds[name],preds.elo,preds.cutoff),'vs_efficiency':paired(preds.y,preds[name],preds.efficiency,preds.cutoff),'calibrated_vs_elo_calibrated':paired(preds.y,preds[name+'_calibrated'],preds.elo_calibrated,preds.cutoff),'calibrated_vs_efficiency_calibrated':paired(preds.y,preds[name+'_calibrated'],preds.efficiency_calibrated,preds.cutoff)} for name in MODELS}
    strata={}
    for name in MODELS:
        strata[name]={}
        for field,groups in [('month',preds.cutoff.str[:7]),('provider_season_type',preds.season_type.astype(str)),('history',pd.Series(np.where(preds.history_min<5,'<5 prior games','>=5 prior games'),index=preds.index)),('rating_gap',pd.Series(np.where(preds.elo_diff.abs()<100,'close Elo gap<100','wide Elo gap>=100'),index=preds.index))]:
            strata[name][field]={str(g):metrics(preds.loc[ix,'y'],preds.loc[ix,name]) for g,ix in groups.groupby(groups).groups.items()}
    stress={}
    for name,cols in MODELS.items():
        m=models[name];xe=features.loc[ev,cols].copy();allmissing=xe.astype(float).copy();allmissing.loc[:,:]=np.nan
        nominal_zero=m.decision_function(xe)-m.steps[-1][1].intercept_[0]
        stress[name]={'all_feature_source_missing_unvalidated_model_output':metrics(preds.y,m.predict_proba(allmissing)[:,1]),'zero_nominal_home_intercept':metrics(preds.y,sigmoid(nominal_zero)),'recommended_operational_policy':'block model-specific prediction if required history source stale/missing/identity invalid; do not silently use these stress outputs; report actionable reason. Unknown venue requires explicit nominal-side assumption or blocked scope.'}
    coverage={'total_games':len(features),'train_games':int(tr.sum()),'calibration_games':int(cal.sum()),'evaluation_games':int(ev.sum()),'teams':int(data.team_id.nunique()),'provider_season':2024,'division_scope_verified':False,'historical_publication_completeness':0,'venue_classification_unknown_fraction':1.,'provider_neutral_field_present':False,'evaluation_prediction_coverage':1.,'no_history_either_team_fraction':float((features.history_min==0).mean()),'evaluation_no_history_either_team_fraction':float((features.loc[ev,'history_min']==0).mean()),'raw_features_missing_fraction':features[list({c for cs in MODELS.values() for c in cs})].isna().mean().to_dict(),'quarantined_ids_in_cohort':[],'eligibility':'L2 development using explicit >=24h reconstructed embargo; source rights/vintage and score corrections unknown, no L3 qualification','whole_day_embargo_hours_min':24,'excluded_games':0,'score_ties':int((data.team_score==data.opponent_team_score).sum()/2)}
    for part,ix in [('train',tr),('calibration',cal),('evaluation',ev)]:coverage[part+'_first_cutoff']=features.loc[ix,'cutoff'].min();coverage[part+'_last_cutoff']=features.loc[ix,'cutoff'].max()
    summary={'version':'cbb-2c-20261217-v1','protocol_sha256':digest(EV/'protocol_v1.json'),'input_sha256':expected,'feature_build_seconds':build_s,'coverage':coverage,'selected_on_calibration_raw_brier':selected,'calibration_selection_brier':cal_brier,'models':results,'paired_comparisons':comparisons,'qualification':{'gate_a':'retain reproducible models for targeted development; retrospective evidence only','gate_b':'not eligible: historical venue/complete live source identity-freshness pipeline unverified; no independent timing/rights clearance or missing-source reliability','gate_c':'not eligible: no independent prospective results or owner promotion approval'},'blocked_families':['verified true-neutral effects','roster continuity/returning minutes','prior-season shrinkage without acquired earlier season','matched frozen-model/challenger comparison: same-game archived forecasts not established'],'frozen_models_comparison':'Existing challenger remains unchanged. This 2023-24 provider archive is a different cohort than original 1,890 paired games; no direct superiority claim.'}
    write_json(out/'summary.json',summary);write_json(out/'strata.json',strata);write_json(out/'robustness.json',stress);preds.to_csv(out/'evaluation_predictions.csv',index=False)
    # Historical feature table and mutable-sized state stay local, outside Git.
    local=Path('/workspace/bp-phase2c-data/cbb/v2');local.mkdir(parents=True,exist_ok=False);features.to_parquet(local/'features.parquet',index=False)
    write_json(local/'ratings_state.json',{'last_processed_day':features.cutoff.max(),'state':states,'pending_game_ids':[str(a['game_id']) for _,games in pending for a,b in games],'note':'state excludes embargoed last days; not a live model deployment artifact'})
    write_json(out/'dataset_manifest.json',{'source':{'path':str(SOURCE),'sha256':expected},'derived':[{'path':str(p),'sha256':digest(p),'bytes':p.stat().st_size} for p in local.iterdir()],'compact':[{'path':str(p.relative_to(ROOT)),'sha256':digest(p),'bytes':p.stat().st_size} for p in sorted(out.iterdir())]})
    print(json.dumps({'selected':selected,'coverage':coverage,'models':{k:{'accuracy':v['raw']['accuracy'],'brier':v['raw']['brier'],'log_loss':v['raw']['log_loss']} for k,v in results.items()}}))
if __name__=='__main__':run()
