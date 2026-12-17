"""Isolated, finite NHL Phase 2C development. No production imports or writes.

Raw payloads stay local. Outcome fields are consumed only as labels/after-day
updates. Shot estimators are frozen before scoring subsequent event histories.
"""
from pathlib import Path
from collections import defaultdict
import json, math, hashlib, time, platform
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

ROOT=Path(__file__).resolve().parents[2]
EV=ROOT/'reports/bp_sports_2_0_phase2c/evidence/nhl/v4'
LOCAL=Path('/workspace/bp-phase2c-data/nhl/v4')
MAN=ROOT/'reports/bp_sports_2_0_phase2b/evidence/nhl/prefix_2024_v1/dataset_manifest.json'
PROTOCOL=ROOT/'research/phase2c_20261217/nhl_protocol_v3.json'
CANONICAL_IDS=frozenset([1,2,3,4,5,6,7,8,9,10,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,28,29,30,52,54,55,59])
TYPES=['wrist','slap','snap','backhand','tip-in','deflected','wrap-around']
SHOTCOLS=['distance','angle','own_skaters','opp_skaters','period','rebound_proxy','previous_dt','previous_distance']+['type_'+t for t in TYPES]+['type_other']
BASE=['elo_diff','rest_diff','b2b_diff','goal_diff5','win_rate5','history_count_diff','neutral']
GEOM=['distance_diff','near_diff','angle_diff','ev_shots_diff','pp_shots_diff','pk_shots_diff']
SQ=['sq_diff']
GOALIE=['goalie_sv_diff','goalie_workload_diff']

def dump(path,obj):
    with path.open('x') as f:json.dump(obj,f,indent=2,allow_nan=False);f.write('\n')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def stamp(value):
    t=pd.Timestamp(value)
    if t.tzinfo is None:raise ValueError('Naive source event clock')
    return t.tz_convert('UTC')
def event_secs(e):
    mm,ss=map(int,e['timeInPeriod'].split(':'))
    return (int(e['periodDescriptor']['number'])-1)*1200+mm*60+ss

def extract_shots(game):
    """Use a common feature whitelist for successful/unsuccessful attempts.

    No score, shooter goal totals, save/outcome code, goal-only strength or actual
    current goalie identity is an input. Both-goalie manpower is a declared scope
    restriction. Blocked attempts and shootouts are outside the target.
    """
    h,a=int(game['homeTeam']['id']),int(game['awayTeam']['id'])
    if h==a or h not in CANONICAL_IDS or a not in CANONICAL_IDS:raise ValueError('Invalid canonical team IDs')
    date=stamp(game['startTimeUTC']).date().isoformat();rows=[];prev=None;seen=set();excluded=defaultdict(int)
    for e in sorted(game['plays'],key=lambda e:e['sortOrder']):
        key=e['eventId']
        if key in seen:raise ValueError('Duplicate event ID')
        seen.add(key)
        kind=e['typeDescKey'];d=e.get('details',{});own=d.get('eventOwnerTeamId')
        if kind not in ['goal','shot-on-goal','missed-shot'] or e['periodDescriptor'].get('periodType')=='SO':
            if kind=='blocked-shot':excluded['blocked_attempts']+=1
            prev=e;continue
        if own not in [h,a]:raise ValueError('Unknown shot team')
        x,y=d.get('xCoord'),d.get('yCoord');side=e.get('homeTeamDefendingSide');code=e.get('situationCode','')
        if not isinstance(x,(int,float)) or not isinstance(y,(int,float)) or not math.isfinite(x+y) or abs(x)>100 or abs(y)>42.5 or side not in ['left','right']:
            excluded['geometry_or_orientation']+=1;prev=e;continue
        if len(code)!=4 or not code.isdigit() or code[0]!=code[3] or code[0]!='1' or not all(3<=int(v)<=5 for v in code[1:3]):
            excluded['empty_net_or_unknown_manpower']+=1;prev=e;continue
        attack=(89 if side=='left' else -89)*(1 if own==h else -1)
        dx=abs(attack-x);distance=math.hypot(dx,y);angle=math.degrees(math.atan2(abs(y),max(dx,.1)))
        os,ps=(int(code[2]),int(code[1])) if own==h else (int(code[1]),int(code[2]))
        dt=30.;pdistance=100.;reb=0
        if prev and prev['periodDescriptor']['number']==e['periodDescriptor']['number']:
            dt=max(0,min(event_secs(e)-event_secs(prev),30))
            prevd=prev.get('details',{});px,py=prevd.get('xCoord'),prevd.get('yCoord')
            if isinstance(px,(int,float)) and isinstance(py,(int,float)) and math.isfinite(px+py):pdistance=min(math.hypot(x-px,y-py),200)
            reb=int(prev['typeDescKey'] in ['shot-on-goal','missed-shot'] and prevd.get('eventOwnerTeamId')==own and dt<=3)
        typ=d.get('shotType','other')
        row=dict(game_id=game['id'],event_id=key,date=date,team_id=own,distance=distance,angle=angle,own_skaters=os,opp_skaters=ps,period=min(int(e['periodDescriptor']['number']),4),rebound_proxy=reb,previous_dt=dt,previous_distance=pdistance,goal=int(kind=='goal'))
        for t in TYPES:row['type_'+t]=int(typ==t)
        row['type_other']=int(typ not in TYPES);rows.append(row);prev=e
    return rows,dict(excluded)

def metrics(y,p):
    y=np.asarray(y,dtype=int);p=np.asarray(p,dtype=float)
    if not len(y):return {'n':0}
    q=np.clip(p,1e-12,1-1e-12);correct=(p>=.5)==y
    bins=[];ece=0
    for lo in np.linspace(0,.9,10):
        mask=(p>=lo)&(p<lo+.1 if lo<.9 else p<=1)
        if mask.sum():
            gap=abs(float(y[mask].mean()-p[mask].mean()));ece+=mask.mean()*gap
            bins.append({'lower':round(float(lo),2),'n':int(mask.sum()),'mean_p':float(p[mask].mean()),'home_win_rate':float(y[mask].mean())})
    slope=intercept=None
    if len(set(y))==2:
        c=LogisticRegression(C=1000,max_iter=500).fit(np.log(q/(1-q))[:,None],y);slope=float(c.coef_[0,0]);intercept=float(c.intercept_[0])
    conf=np.maximum(p,1-p);cb=[]
    for lo,hi in [(0.5,.6),(.6,.7),(.7,.8),(.8,1.00001)]:
        mask=(conf>=lo)&(conf<hi)
        cb.append({'range':[lo,min(hi,1)],'n':int(mask.sum()),'accuracy':float(correct[mask].mean()) if mask.sum() else None,'mean_confidence':float(conf[mask].mean()) if mask.sum() else None})
    return {'n':len(y),'wins':int(correct.sum()),'losses':int((~correct).sum()),'accuracy':float(correct.mean()),'brier':float(np.mean((p-y)**2)),'log_loss':float(-np.mean(y*np.log(q)+(1-y)*np.log(1-q))),'ece':float(ece),'slope':slope,'intercept':intercept,'reliability':bins,'confidence_buckets':cb,'p_min':float(p.min()),'p_max':float(p.max())}

def paired(y,base,cand,dates,n=1000):
    y=np.asarray(y);base=np.asarray(base);cand=np.asarray(cand);weeks=pd.DatetimeIndex(pd.to_datetime(dates)).to_period('W').astype(str).to_numpy();groups=np.unique(weeks);rng=np.random.default_rng(23617)
    ac=((cand>=.5)==y).astype(float)-((base>=.5)==y).astype(float);br=(base-y)**2-(cand-y)**2
    boot=[]
    for _ in range(n):
        ix=np.concatenate([np.flatnonzero(weeks==g) for g in rng.choice(groups,len(groups),replace=True)])
        boot.append([float(ac[ix].mean()),float(br[ix].mean())])
    return {'accuracy_improvement':float(ac.mean()),'brier_reduction':float(br.mean()),'accuracy_95ci':np.quantile(np.asarray(boot)[:,0],[.025,.975]).tolist(),'brier_reduction_95ci':np.quantile(np.asarray(boot)[:,1],[.025,.975]).tolist(),'bootstrap_unit':'UTC week, paired games; conditional on development; few clusters and repeated teams limit inference','weeks':len(groups),'replicates':n,'discordant':int(np.sum(((base>=.5)==y)!=((cand>=.5)==y)))}

def pregame_features(games,shots,shot_predictions):
    """Sequential full-day snapshots. A target score only updates later days."""
    ds=pd.DataFrame(shots);ds['sq']=shot_predictions
    # Event outcome and shots are only aggregated as completed previous-game facts.
    sg={}
    for (gid,tid),s in ds.groupby(['game_id','team_id']):
        sg[(gid,tid)]={'distance':float(s.distance.mean()),'angle':float(s.angle.mean()),'near':float(s.distance.lt(25).mean()),'ev_shots':int((s.own_skaters==s.opp_skaters).sum()),'pp_shots':int((s.own_skaters>s.opp_skaters).sum()),'pk_shots':int((s.own_skaters<s.opp_skaters).sum()),'sq':float(s.sq.sum()) if s.sq.notna().any() else None}
    ratings=defaultdict(lambda:1500.);hist=defaultdict(list);out=[];pending=[]
    grouped=defaultdict(list)
    for g in games:grouped[stamp(g['startTimeUTC']).date().isoformat()].append(g)
    for date,day in sorted(grouped.items()):
        ready=[v for v in pending if pd.Timestamp(v['date']) < pd.Timestamp(date)-pd.Timedelta(days=1)]
        pending=[v for v in pending if v not in ready]
        for v in ready:
            for h,a,delta in v['updates']:ratings[h]+=delta;ratings[a]-=delta
            for t,fact in v['facts']:hist[t].append(fact)
        updates=[];facts=[]
        for g in day:
            h,a=g['homeTeam']['id'],g['awayTeam']['id'];neutral=bool(g.get('neutralSite',False));ph,pa=hist[h],hist[a]
            def profile(p,team):
                if not p:return {'rest':np.nan,'b2b':0.,'goal_diff':0.,'win_rate':.5,'history_count':0.,'distance':np.nan,'angle':np.nan,'near':np.nan,'ev_shots':np.nan,'pp_shots':np.nan,'pk_shots':np.nan,'sq':np.nan,'goalie_sv':np.nan,'goalie_workload':np.nan,'source_max_date':None}
                recent=p[-5:];prior_schedule=[stamp(v['startTimeUTC']).date().isoformat() for v in games if team in [v['homeTeam']['id'],v['awayTeam']['id']] and stamp(v['startTimeUTC']).date().isoformat()<date];rest=max((pd.Timestamp(date)-pd.Timestamp(max(prior_schedule))).days-1,0) if prior_schedule else 0;d={'rest':min(rest,7),'b2b':float(rest==0),'goal_diff':sum(x['gd'] for x in recent)/(len(recent)+3),'win_rate':(sum(x['win'] for x in recent)+1.5)/(len(recent)+3),'history_count':len(p),'source_max_date':p[-1]['date']}
                for key in ['distance','angle','near','ev_shots','pp_shots','pk_shots','sq']:
                    vals=[x[key] for x in recent if x.get(key) is not None and np.isfinite(x[key])];d[key]=float(np.mean(vals)) if vals else np.nan
                sav=sum(x['goalie_shots']-x['goalie_goals'] for x in recent);sog=sum(x['goalie_shots'] for x in recent);d['goalie_sv']=(sav+90.5)/(sog+100);d['goalie_workload']=sog/len(recent)
                return d
            hp,ap=profile(ph,h),profile(pa,a);elo=(ratings[h]-ratings[a]+(0 if neutral else 55))/400
            row={'game_id':g['id'],'date':date,'home_team_id':h,'away_team_id':a,'y':int(g['homeTeam']['score']>g['awayTeam']['score']),'elo_diff':elo,'neutral':int(neutral),'source_max_date_home':hp['source_max_date'],'source_max_date_away':ap['source_max_date'],'elo_p':1/(1+10**(-elo))}
            for src,dst in [('rest','rest_diff'),('b2b','b2b_diff'),('goal_diff','goal_diff5'),('win_rate','win_rate5'),('history_count','history_count_diff')]+[(k,k+'_diff') for k in ['distance','near','angle','ev_shots','pp_shots','pk_shots','sq','goalie_sv','goalie_workload']]:row[dst]=hp[src]-ap[src]
            out.append(row);p=row['elo_p'];updates.append((h,a,20*(row['y']-p)))
            # Delayed team updates, including observed goalies pooled at team level.
            for t,o,win in [(h,a,row['y']),(a,h,1-row['y'])]:
                vals=sg.get((g['id'],t),{}).copy();against=ds[(ds.game_id==g['id'])&(ds.team_id==o)]
                # Save percentage denominator is shots-on-goal+goals, not all attempts.
                vals.update(date=date,gd=g['homeTeam']['score']-g['awayTeam']['score'] if t==h else g['awayTeam']['score']-g['homeTeam']['score'],win=win,goalie_shots=g['_goalies'][t][0],goalie_goals=g['_goalies'][t][1]);facts.append((t,vals))
        pending.append({'date':date,'updates':updates,'facts':facts})
    return pd.DataFrame(out)

def fit_model(x,y):
    p=make_pipeline(SimpleImputer(strategy='median',add_indicator=True,keep_empty_features=True),StandardScaler(),LogisticRegression(C=1,max_iter=500,random_state=23617))
    return p.fit(x,y)
def fitted_bundle(model,cols):
    imp,sc,lr=model.steps[0][1],model.steps[1][1],model.steps[2][1]
    return {'features':cols,'imputation_medians':imp.statistics_.tolist(),'missing_indicator_columns':imp.indicator_.features_.tolist(),'mean':sc.mean_.tolist(),'scale':sc.scale_.tolist(),'coef':lr.coef_.tolist(),'intercept':lr.intercept_.tolist(),'classes':lr.classes_.tolist()}
def platt(y,p):
    q=np.clip(np.asarray(p,dtype=float),1e-8,1-1e-8);return LogisticRegression(C=1,max_iter=500).fit(np.log(q/(1-q))[:,None],y)
def apply_platt(c,p):
    q=np.clip(np.asarray(p,dtype=float),1e-8,1-1e-8);return c.predict_proba(np.log(q/(1-q))[:,None])[:,1]
def guarded_prediction(model,frame,cols,stale=False):
    ids=frame[['home_team_id','away_team_id']]
    if ids.isna().any().any() or not ids.isin(CANONICAL_IDS).all().all() or (ids.home_team_id==ids.away_team_id).any():raise ValueError('Invalid identities; prediction blocked')
    x=frame.copy()
    if stale:
        x.loc[:,[c for c in cols if c not in BASE]]=np.nan
    return model.predict_proba(x[cols])[:,1]

def run():
    t0=time.perf_counter();EV.mkdir(parents=True,exist_ok=False);LOCAL.mkdir(parents=True,exist_ok=False)
    protocol=json.loads(PROTOCOL.read_text());dump(EV/'protocol.json',protocol)
    manifest=json.loads(MAN.read_text());games=[];shots=[];excluded=defaultdict(int);receipts=[]
    target_path=Path('/workspace/bp-phase2b-data/nhl/prefix_2024_v1/targets.json');assert sha(target_path)==manifest['targets_sha256'];targets=json.loads(target_path.read_text())
    for rec in manifest['sources']:
        p=Path(rec['raw_path']);assert sha(p)==rec['payload_sha256'];g=json.loads(p.read_text());exp=targets[str(g['id'])]
        if [g['homeTeam']['id'],g['awayTeam']['id']]!=[exp['homeTeam']['id'],exp['awayTeam']['id']]:raise ValueError('Orientation mismatch')
        if g['gameState'] not in ['OFF','FINAL'] or g['gameType']!=2:raise ValueError('Incomplete/nonregular game')
        g['neutralSite']=exp.get('neutralSite',False);s,exc=extract_shots(g);shots.extend(s)
        for k,v in exc.items():excluded[k]+=v
        # Pool all observed goalies from prior games. No target-game starter queried.
        pooled={t:[0,0] for t in [g['homeTeam']['id'],g['awayTeam']['id']]}
        for e in g['plays']:
            if e['typeDescKey'] not in ['goal','shot-on-goal'] or e['periodDescriptor'].get('periodType')=='SO':continue
            d=e.get('details',{});owner=d.get('eventOwnerTeamId');gid=d.get('goalieInNetId')
            if gid is not None and owner in pooled:
                defending=next(t for t in pooled if t!=owner);pooled[defending][0]+=1;pooled[defending][1]+=int(e['typeDescKey']=='goal')
        g['_goalies']=pooled;games.append(g);receipts.append({'game_id':g['id'],'sha256':rec['payload_sha256']})
    shots=pd.DataFrame(shots).sort_values(['date','game_id','event_id']).reset_index(drop=True)
    shots.to_parquet(LOCAL/'shots.parquet',index=False)
    st=shots.date.lt('2024-10-20');sc=shots.date.ge('2024-10-21')&shots.date.lt('2024-10-31');se=shots.date.ge('2024-11-01')
    shot_out={};shot_models={};shot_time=time.perf_counter()
    configs={'shot_logistic':lambda:make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=500,random_state=23617)),'shot_nonlinear':lambda:HistGradientBoostingClassifier(max_iter=80,max_leaf_nodes=7,learning_rate=.07,l2_regularization=10,random_state=23617)}
    for name,factory in configs.items():
        began=time.perf_counter();m=factory().fit(shots.loc[st,SHOTCOLS],shots.loc[st,'goal']);elapsed=time.perf_counter()-began
        pc=m.predict_proba(shots.loc[sc,SHOTCOLS])[:,1];pe=m.predict_proba(shots.loc[se,SHOTCOLS])[:,1];c=platt(shots.loc[sc,'goal'],pc)
        shot_out[name]={'train_n':int(st.sum()),'calibration_n':int(sc.sum()),'evaluation':metrics(shots.loc[se,'goal'],pe),'evaluation_calibrated':metrics(shots.loc[se,'goal'],apply_platt(c,pe)),'train_seconds':elapsed,'evaluation_games':int(shots.loc[se,'game_id'].nunique()),'training_last_date':shots.loc[st,'date'].max(),'first_scored_date':shots.loc[shots.date.ge('2024-10-21'),'date'].min(),'calibration':{'coef':c.coef_.tolist(),'intercept':c.intercept_.tolist()}}
        if name=='shot_logistic':dump(EV/'shot_logistic_weights.json',{'version':'nhl-shot-logistic-v2','trained_before':'2024-10-20','columns':SHOTCOLS,'scale_mean':m[0].mean_.tolist(),'scale':m[0].scale_.tolist(),'coef':m[1].coef_.tolist(),'intercept':m[1].intercept_.tolist(),'target':protocol['shot_target']})
        # Native sklearn estimator retained only locally; version/hash recorded.
        import pickle
        with (LOCAL/(name+'.pkl')).open('xb') as f:pickle.dump(m,f)
        shot_models[name]=m
    # Fixed logistic estimator is the predeclared team history input, independent
    # of which shot model later scores better. Earlier attempts remain null.
    ps=np.full(len(shots),np.nan);score_mask=shots.date.ge('2024-10-21');ps[score_mask]=shot_models['shot_logistic'].predict_proba(shots.loc[score_mask,SHOTCOLS])[:,1]
    shots['research_sq']=ps;shots.to_parquet(LOCAL/'shots_with_predictions.parquet',index=False)
    frame=pregame_features(games,shots.to_dict('records'),ps).sort_values(['date','game_id']).reset_index(drop=True)
    frame.to_parquet(LOCAL/'pregame.parquet',index=False)
    tr=frame.date.lt('2024-11-09');va=frame.date.ge('2024-11-10')&frame.date.lt('2024-11-23');ca=frame.date.ge('2024-11-24')&frame.date.lt('2024-12-06');te=frame.date.ge('2024-12-07')
    families={'rating_control':BASE,'geometry_manpower':BASE+GEOM,'shot_quality':BASE+SQ,'team_goalie':BASE+GOALIE}
    results={};models={};pred=frame[['game_id','date','home_team_id','away_team_id','y']].copy();pred['split']=np.select([tr,va,ca,te],['train','validation','calibration','evaluation'],default='embargo');pred['elo_fixed']=frame.elo_p
    fitted={};valid_gains=[]
    for name,cols in list(families.items()):
        began=time.perf_counter();m=fit_model(frame.loc[tr,cols],frame.loc[tr,'y']);elapsed=time.perf_counter()-began;models[name]=m;fitted[name]=cols
        allp=guarded_prediction(m,frame,cols);pred[name]=allp
        c=platt(frame.loc[ca,'y'],allp[ca]);pred[name+'_platt']=apply_platt(c,allp)
        vm=metrics(frame.loc[va,'y'],allp[va]);em=metrics(frame.loc[te,'y'],allp[te]);cm=metrics(frame.loc[te,'y'],pred.loc[te,name+'_platt'])
        results[name]={'features':cols,'validation':vm,'evaluation':em,'evaluation_calibrated':cm,'train_n':int(tr.sum()),'validation_n':int(va.sum()),'calibration_n':int(ca.sum()),'coverage':1.,'training_seconds':elapsed,'evidence_level':'L2 constrained historical development, not independent/PIT','gate_A_research':True,'gate_B_shadow':False,'gate_C_production':False,'calibrator':{'coef':c.coef_.tolist(),'intercept':c.intercept_.tolist(),'fit_block':'2024-11-24 <= UTC date <2024-12-06'}}
        dump(EV/(name+'_bundle.json'),{'version':'nhl-'+name+'-v2','protocol_sha256':sha(PROTOCOL),'weights':fitted_bundle(m,cols),'calibration':results[name]['calibrator'],'train_last_date':frame.loc[tr,'date'].max(),'locked':True,'live_eligible':False})
        if name!='rating_control' and vm['brier']<results['rating_control']['validation']['brier']:valid_gains.append(name)
    # One combined model only if individual family validation supports it.
    if len(valid_gains)>=2:
        name='combined_validated';cols=BASE+sum([[c for c in families[n] if c not in BASE] for n in valid_gains],[]);cols=list(dict.fromkeys(cols));m=fit_model(frame.loc[tr,cols],frame.loc[tr,'y']);models[name]=m;fitted[name]=cols;pred[name]=guarded_prediction(m,frame,cols);c=platt(frame.loc[ca,'y'],pred.loc[ca,name]);pred[name+'_platt']=apply_platt(c,pred[name]);results[name]={'features':cols,'validation':metrics(frame.loc[va,'y'],pred.loc[va,name]),'evaluation':metrics(frame.loc[te,'y'],pred.loc[te,name]),'evaluation_calibrated':metrics(frame.loc[te,'y'],pred.loc[te,name+'_platt']),'train_n':int(tr.sum()),'validation_n':int(va.sum()),'calibration_n':int(ca.sum()),'coverage':1.,'evidence_level':'L2 constrained development','gate_A_research':True,'gate_B_shadow':False,'gate_C_production':False};dump(EV/(name+'_bundle.json'),{'version':'nhl-combined-v2','weights':fitted_bundle(m,cols),'calibrator':{'coef':c.coef_.tolist(),'intercept':c.intercept_.tolist()},'locked':True,'live_eligible':False})
    base=pred.loc[te,'rating_control'];y=frame.loc[te,'y'];dates=frame.loc[te,'date']
    for name in results:
        results[name]['paired']=paired(y,base,pred.loc[te,name],dates)
        results[name]['paired_calibrated_vs_calibrated_control']=paired(y,pred.loc[te,'rating_control_platt'],pred.loc[te,name+'_platt'],dates)
        results[name]['evaluation_blocks']={str(k):metrics(z.y,z[name]) for k,z in pred.loc[te].assign(block=pd.to_datetime(dates).dt.to_period('W').astype(str)).groupby('block')}
        results[name]['research_priority']=('retain for targeted follow-up' if results[name]['validation']['brier']<results['rating_control']['validation']['brier'] and results[name]['evaluation']['brier']<results['rating_control']['evaluation']['brier'] else 'no demonstrated incremental development value; stop this fixed family') if name!='rating_control' else 'retain transparent comparator'
    results['elo_fixed']={'evaluation':metrics(y,pred.loc[te,'elo_fixed']),'paired':paired(y,base,pred.loc[te,'elo_fixed'],dates),'coverage':1.}
    robust={}
    for name,m in models.items():
        cols=fitted[name];rf={}
        scenarios={'geometry_missing':GEOM,'PP_missing':['pp_shots_diff'],'PK_missing':['pk_shots_diff'],'unknown_goalie':GOALIE,'all_advanced_missing':GEOM+SQ+GOALIE,'Seattle_incident_missing_PP_PK_goalie':['pp_shots_diff','pk_shots_diff']+GOALIE}
        for scenario,missing in scenarios.items():
            x=frame.loc[te].copy();affected=[c for c in missing if c in x];x.loc[:,affected]=np.nan;p=guarded_prediction(m,x,cols);rf[scenario]={'metrics':metrics(y,p),'finite':bool(np.isfinite(p).all()),'mean_abs_probability_change':float(np.abs(p-pred.loc[te,name]).mean()),'policy':'training median plus explicit missing indicators; no probability cap; controlled fallback to baseline required before live use'}
        p=guarded_prediction(m,frame.loc[te],cols,stale=True);rf['stale_over_7days']={'metrics':metrics(y,p),'finite':bool(np.isfinite(p).all()),'policy':'advanced features withheld; current raw control not independently freshness-verified'}
        invalid=frame.loc[te].copy();invalid.iloc[0,invalid.columns.get_loc('home_team_id')]=invalid.iloc[0].away_team_id
        try:guarded_prediction(m,invalid,cols);raise AssertionError('invalid ID not blocked')
        except ValueError:rf['invalid_identity']={'blocked':True}
        robust[name]=rf
    pred.to_csv(EV/'team_predictions.csv',index=False)
    dump(EV/'source_validation.json',{'raw_games_verified':len(games),'manifest_sha256':sha(MAN),'targets_sha256':sha(target_path),'source_hashes':receipts,'shot_rows':len(shots),'unblocked_goals':int(shots.goal.sum()),'shot_exclusions':dict(excluded),'shot_feature_missingness':shots[SHOTCOLS].isna().mean().to_dict(),'duplicate_game_event_rows':int(shots.duplicated(['game_id','event_id']).sum()),'historical_publication_coverage':0,'canonical_teams':len(set(frame.home_team_id)|set(frame.away_team_id)),'all_target_day_excluded':bool(all(frame.source_max_date_home.dropna()<frame.loc[frame.source_max_date_home.notna(),'date']) and all(frame.source_max_date_away.dropna()<frame.loc[frame.source_max_date_away.notna(),'date'])),'no_network_downloads':True})
    dump(EV/'shot_results.json',{'models':shot_out,'evaluation_constant_train_goal_rate':metrics(shots.loc[se,'goal'],np.full(se.sum(),shots.loc[st,'goal'].mean())),'target':protocol['shot_target'],'independent_commercial_xg_claim':False,'research_only':True,'shot_total_seconds':time.perf_counter()-shot_time})
    dump(EV/'team_results.json',{'models':results,'splits':{k:int(m.sum()) for k,m in [('train',tr),('validation',va),('calibration',ca),('evaluation',te)]},'raw_missingness':frame[BASE+GEOM+SQ+GOALIE].isna().mean().to_dict(),'evaluation_missingness':frame.loc[te,BASE+GEOM+SQ+GOALIE].isna().mean().to_dict(),'calibration_separate':True,'formal_independent_evaluation':None,'no_qualification_claim':True,'frozen_production_comparison':'No same-cutoff frozen forecasts established for 2024 prefix; ratings are a different research comparator','combined_rule':{'validation_improving_families':valid_gains,'combined_run':len(valid_gains)>=2}})
    dump(EV/'robustness.json',robust)
    dump(EV/'local_artifacts.json',{'files':[{'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(LOCAL.iterdir()) if p.is_file()],'protocol_sha256':sha(PROTOCOL),'python':platform.python_version(),'total_seconds':time.perf_counter()-t0,'thread_policy':'OMP/OPENBLAS/MKL threads1','reproduce':'OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /tmp/bp-audit-venv/bin/python -m research.phase2c_20261217.nhl_research; choose new paths/version before rerun','capture_shadow_activated':False})
    print(json.dumps({'shot_rows':len(shots),'team_games':len(frame),'splits':{k:int(m.sum()) for k,m in [('train',tr),('validation',va),('calibration',ca),('evaluation',te)]},'results':{k:{'accuracy':v['evaluation']['accuracy'],'brier':v['evaluation']['brier'],'log_loss':v['evaluation']['log_loss']} for k,v in results.items()},'seconds':time.perf_counter()-t0},indent=2))
if __name__=='__main__':run()
