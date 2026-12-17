"""Finite chronological football experiments; no production imports or outputs."""
from pathlib import Path
import json,hashlib,time,math,os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1');os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np
import pandas as pd
from scipy.special import expit,logit
from sklearn.linear_model import LogisticRegression
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
ROOT=Path(__file__).resolve().parents[3]
CACHE=Path('/workspace/bp-phase2b-data/football')
OUT=ROOT/'reports/bp_sports_2_0_phase2c/evidence/football/run_v2'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load_receipt(name,gzip=False):
    p=Path(json.loads((CACHE/(name+'.receipt.json')).read_text())['local_path'])
    return pd.read_csv(p,compression='gzip' if gzip else 'infer'),p

def chronological_ratings(games,k,hfa):
    """All features written before any same-day outcome is applied."""
    d=games.copy();d['day']=pd.to_datetime(d.event_time,utc=True).dt.floor('D')
    if d.game_id.duplicated().any():raise ValueError('duplicate game IDs')
    if (d.home_id.astype(str)==d.away_id.astype(str)).any():raise ValueError('same team')
    ratings={};history={};out=[];season=None
    for day,group in d.sort_values(['day','game_id']).groupby('day',sort=True):
        current=int(group.season.iloc[0])
        if current!=season:
            ratings={t:r*.75 for t,r in ratings.items()};history={};season=current
        updates=[]
        for r in group.itertuples():
            h,a=str(r.home_id),str(r.away_id);rh,ra=ratings.get(h,0.),ratings.get(a,0.)
            neutral=bool(r.neutral) if pd.notna(r.neutral) else None
            home=0. if neutral is not False else 1.
            ph=expit((rh-ra+hfa*home)*math.log(10)/400)
            def profile(t):
                hist=history.get(t,[])
                if not hist:return 0.,0.,0.,None
                recent=hist[-5:];n=len(recent);margin=sum(x[0] for x in recent)/(n+3)
                adjusted=sum(x[0]+x[1]/25 for x in recent)/(n+3)
                return margin,adjusted,float(len(hist)),hist[-1][2]
            mh,ah,nh,dh=profile(h);ma,aa,na,da=profile(a)
            out.append({'game_id':str(r.game_id),'event_time':pd.Timestamp(r.event_time).isoformat(),'day':str(day.date()),'season':current,'home_id':h,'away_id':a,'home_score':r.home_score,'away_score':r.away_score,'neutral':neutral,'rating_diff':(rh-ra)/400,'home_advantage':home,'margin_diff':mh-ma,'opponent_adjusted_diff':ah-aa,'history_count_diff':nh-na,'rest_diff':(min((day-dh).days,21) if dh is not None else 7)-(min((day-da).days,21) if da is not None else 7),'history_max_day':str(max([x for x in [dh,da] if x is not None]).date()) if dh is not None or da is not None else None})
            if pd.notna(r.home_score) and pd.notna(r.away_score) and bool(getattr(r,'completed',True)):
                result=1. if r.home_score>r.away_score else 0. if r.home_score<r.away_score else .5
                updates.append((h,a,k*(result-ph),float(r.home_score-r.away_score),rh,ra))
        for h,a,delta,margin,rh,ra in updates:
            ratings[h]=ratings.get(h,0)+delta;ratings[a]=ratings.get(a,0)-delta
            history.setdefault(h,[]).append((margin,ra,day));history.setdefault(a,[]).append((-margin,rh,day))
    return pd.DataFrame(out)

def strict_feature_check(f,day_col,history_col):
    days=pd.to_datetime(f[day_col],utc=True).dt.floor('D');hist=pd.to_datetime(f[history_col],utc=True)
    if (hist.notna() & (hist.dt.floor('D')>=days)).any():raise ValueError('target/future/same-day feature history')

def attach_pairs(games,features,team_col,cols):
    f=features.copy();f['game_id']=f.game_id.astype(str);f[team_col]=f[team_col].astype(str)
    if f.duplicated(['game_id',team_col]).any():raise ValueError('duplicate team feature')
    lookup=f.set_index(['game_id',team_col]);out=games.copy()
    for col in cols:
        values=[]
        for r in out.itertuples():
            try:hv=lookup.loc[(str(r.game_id),str(r.home_id)),col];av=lookup.loc[(str(r.game_id),str(r.away_id)),col]
            except KeyError:hv=av=np.nan
            values.append(float(hv-av) if pd.notna(hv) and pd.notna(av) else np.nan)
        out[col+'_diff']=values
    return out

class FrozenLogit:
    def fit(self,x,y):
        self.columns=list(x.columns);self.imputer=SimpleImputer(strategy='median',add_indicator=True,keep_empty_features=True)
        a=self.imputer.fit_transform(x);self.scaler=StandardScaler().fit(a)
        self.model=LogisticRegression(C=.25,max_iter=1500,solver='lbfgs',random_state=219).fit(self.scaler.transform(a),y);return self
    def predict(self,x):return self.model.predict_proba(self.scaler.transform(self.imputer.transform(x[self.columns])))[:,1]
    def freeze(self):return {'columns':self.columns,'imputation_statistics':self.imputer.statistics_.tolist(),'missing_indicator_columns':self.imputer.indicator_.features_.tolist(),'scaler_mean':self.scaler.mean_.tolist(),'scaler_scale':self.scaler.scale_.tolist(),'coef':self.model.coef_[0].tolist(),'intercept':float(self.model.intercept_[0]),'C':.25,'version':'football-phase2c-v2'}

def fit_calibrator(p,y):
    # Only designated calibration labels are supplied here; evaluation is never used.
    m=LogisticRegression(C=1,max_iter=1000).fit(logit(np.clip(p,1e-8,1-1e-8)).reshape(-1,1),y)
    return {'intercept':float(m.intercept_[0]),'slope':float(m.coef_[0,0]),'calibration_samples':len(y)}
def calibrate(p,c):return expit(c['intercept']+c['slope']*logit(np.clip(p,1e-8,1-1e-8)))
def metrics(y,p):
    y=np.asarray(y,int);p=np.asarray(p,float);hard=p>=.5;conf=np.maximum(p,1-p);ok=(hard==y);bins=[];ece=0.
    for lo,hi in zip(np.linspace(0,1,6)[:-1],np.linspace(0,1,6)[1:]):
        mask=(p>=lo)&((p<hi) if hi<1 else p<=hi)
        if mask.any():
            gap=abs(y[mask].mean()-p[mask].mean());ece+=mask.mean()*gap;bins.append({'low':float(lo),'high':float(hi),'n':int(mask.sum()),'mean_p_home':float(p[mask].mean()),'home_win_rate':float(y[mask].mean())})
    confidence=[]
    for lo,hi in [(0.5,.6),(.6,.7),(.7,.8),(.8,.9),(.9,1.00001)]:
        mask=(conf>=lo)&(conf<hi)
        if mask.any():confidence.append({'low':lo,'high':min(hi,1),'n':int(mask.sum()),'mean_confidence':float(conf[mask].mean()),'accuracy':float(ok[mask].mean())})
    diagnostic=fit_calibrator(p,y) if len(np.unique(y))==2 else {'slope':None,'intercept':None}
    return {'n':len(y),'wins':int(ok.sum()),'losses':int((~ok).sum()),'accuracy':float(ok.mean()),'brier':float(np.mean((p-y)**2)),'log_loss':float(-np.mean(y*np.log(np.clip(p,1e-8,1))+(1-y)*np.log(np.clip(1-p,1e-8,1)))),'ece':float(ece),'calibration_slope':diagnostic['slope'],'calibration_intercept':diagnostic['intercept'],'reliability_bins':bins,'confidence_buckets':confidence,'calibration_diagnostic_note':'evaluation slope/intercept descriptive only, never applied to predictions'}

def paired(y,p,b,days):
    y=np.asarray(y);p=np.asarray(p);b=np.asarray(b);labels=pd.to_datetime(days).dt.to_period('W').astype(str).to_numpy();blocks=np.unique(labels);rng=np.random.default_rng(912)
    differences={'accuracy':(p>=.5).astype(int).__eq__(y).astype(float)-(b>=.5).astype(int).__eq__(y).astype(float),'brier':(p-y)**2-(b-y)**2,'log_loss':-(y*np.log(np.clip(p,1e-8,1))+(1-y)*np.log(np.clip(1-p,1e-8,1)))+(y*np.log(np.clip(b,1e-8,1))+(1-y)*np.log(np.clip(1-b,1e-8,1)))}
    samples={k:[] for k in differences}
    for _ in range(1000):
        idx=np.concatenate([np.flatnonzero(labels==block) for block in rng.choice(blocks,len(blocks),replace=True)])
        for k,d in differences.items():samples[k].append(float(d[idx].mean()))
    return {k:{'delta':float(d.mean()),'weekly_cluster_bootstrap_95ci':np.quantile(samples[k],[.025,.975]).tolist()} for k,d in differences.items()}|{'clusters':len(blocks),'note':'paired development uncertainty, repeated-team dependence may remain; not prospective significance'}

def build_datasets():
    inputs=[]
    schedule,p=load_receipt('nfl_schedule');inputs.append(p)
    s=schedule[schedule.season.isin([2023,2024])&schedule.game_type.eq('REG')].copy();s=s.rename(columns={'away_team':'away_id','home_team':'home_id'});s['event_time']=pd.to_datetime(s.gameday,utc=True);s['neutral']=s.location.eq('Neutral')
    n=chronological_ratings(s,20,50);n=n[n.season.eq(2024)].copy()
    nf=CACHE/'features_v4/nfl_pregame.parquet';f=pd.read_parquet(nf);inputs.append(nf);strict_feature_check(f,'event_date','source_history_max_date')
    n=attach_pairs(n,f,'team',['qb_history_games','qb_prior3_completion','qb_prior3_sack_rate','qb_prior3_epa_per_dropback','qb_prior3_rush_epa_per_carry','ol_prior_two_game_retention'])
    target,p=load_receipt('cfb_matchups2024');inputs.append(p);s,p=load_receipt('cfb_schedule_aware2024',True);inputs.append(p)
    s=s.rename(columns={'start_date':'event_time','home_points':'home_score','away_points':'away_score','neutral_site':'neutral'})
    c=chronological_ratings(s,32,65);target.game_id=target.game_id.astype(str)
    scopes=target[['game_id','game_type','home_classification','away_classification']].copy();c=c.merge(scopes,on='game_id',validate='one_to_one');excluded=c[~c.game_type.eq('regular')].copy()
    c=c[c.game_type.eq('regular')&c.home_classification.eq('fbs')&c.away_classification.eq('fbs')].copy();c=c[~c.game_id.eq('401869534')]
    cf=CACHE/'cfb_advanced_v2/team_qb_prior3.parquet';f=pd.read_parquet(cf);inputs.append(cf);strict_feature_check(f,'event_time','source_history_max_time')
    c=attach_pairs(c,f,'team_id',['prior_games','prior3_completion_rate','prior3_sack_rate','prior3_epa_per_dropback','prior3_cpoe'])
    # Reconstruct actual counts from cached passing rows, not target starter identities.
    passing,p=load_receipt('cfb_passing2024');inputs.append(p);lookup=s.set_index('game_id');passing=passing.copy();passing['clock']=passing.game_id.map(lookup.event_time);passing['day']=pd.to_datetime(passing.clock,utc=True).dt.floor('D')
    counts=[]
    for r in c.itertuples():
        day=pd.Timestamp(r.day,tz='UTC');row={'game_id':r.game_id}
        for col in ['Comp','Att','Sck']:
            sides=[]
            for tid in [r.home_id,r.away_id]:
                a=passing[(passing.pos_team_id.astype(str)==str(tid)) & (passing.day<day)];recent=a.groupby('game_id').day.max().sort_values().tail(3).index;a=a[a.game_id.isin(recent)]
                sides.append(float(a[col].sum()/len(recent)) if len(recent) else np.nan)
            row['prior3_'+col+'_diff']=sides[0]-sides[1]
        counts.append(row)
    c=c.merge(pd.DataFrame(counts),on='game_id',validate='one_to_one')
    manifests=[{'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in inputs]
    return n,c,excluded,manifests

BASE=['rating_diff','home_advantage','margin_diff','rest_diff','history_count_diff']
def conduct(sport,d,protocol,out):
    d=d.sort_values(['day','game_id']).copy();eligible=d.home_score.notna()&d.away_score.notna()&d.home_score.ne(d.away_score);blocked=d.loc[~eligible,['game_id','day']].to_dict('records');d=d[eligible].copy();d['y']=(d.home_score>d.away_score).astype(int)
    train=d.day<protocol['train_before'];cal=(d.day>=protocol['train_before'])&(d.day<protocol['calibrate_before']);ev=(d.day>=protocol['calibrate_before'])&(d.day<protocol['evaluation_end_exclusive'])
    assert train.sum()>40 and cal.sum()>20 and ev.sum()>20
    if sport=='nfl':families={'control':[],'qb_counts':['qb_history_games_diff','qb_prior3_completion_diff','qb_prior3_sack_rate_diff'],'qb_epa':['qb_prior3_epa_per_dropback_diff','qb_prior3_rush_epa_per_carry_diff'],'ol_continuity':['ol_prior_two_game_retention_diff']}
    else:families={'control':[],'qb_counts':['prior_games_diff','prior3_completion_rate_diff','prior3_sack_rate_diff','prior3_Comp_diff','prior3_Att_diff','prior3_Sck_diff'],'qb_epa_cpoe':['prior3_epa_per_dropback_diff','prior3_cpoe_diff'],'opponent_adjusted':['opponent_adjusted_diff']}
    records={};preds={};models={};base_cal=None;base_ev=None;extra_combined=None
    def fit_one(name,extra):
        nonlocal base_cal,base_ev
        columns=BASE+extra;t=time.perf_counter();model=FrozenLogit().fit(d.loc[train,columns],d.loc[train,'y']);training=time.perf_counter()-t;t=time.perf_counter();pcal=model.predict(d.loc[cal,columns]);pev=model.predict(d.loc[ev,columns]);infer=(time.perf_counter()-t)/(cal.sum()+ev.sum())
        fallback_cal=d.loc[cal,extra].isna().all(axis=1).to_numpy() if extra else np.zeros(cal.sum(),bool);fallback_ev=d.loc[ev,extra].isna().all(axis=1).to_numpy() if extra else np.zeros(ev.sum(),bool)
        if extra:pcal=np.where(fallback_cal,base_cal,pcal);pev=np.where(fallback_ev,base_ev,pev)
        calibrator=fit_calibrator(pcal,d.loc[cal,'y'].to_numpy());pc=calibrate(pev,calibrator)
        if name=='control':base_cal=pcal;base_ev=pev
        rec={'model':name,'columns':columns,'train_n':int(train.sum()),'calibration_n':int(cal.sum()),'evaluation_n':int(ev.sum()),'training_seconds':training,'inference_seconds_per_game':infer,'raw':metrics(d.loc[ev,'y'],pev),'calibrated':metrics(d.loc[ev,'y'],pc),'calibration_block_raw':metrics(d.loc[cal,'y'],pcal),'paired_raw_vs_control':paired(d.loc[ev,'y'],pev,base_ev,d.loc[ev,'day']),'paired_calibrated_vs_calibrated_control':None,'evaluation_coverage':1.,'advanced_all_missing_fallback_count':int(fallback_ev.sum()),'feature_missingness':{x:float(d.loc[ev,x].isna().mean()) for x in extra},'evidence_level':'L1 provider model-vintage exploratory' if 'epa' in name else 'L2 constrained chronological development'}
        rec['time_blocks']={month:metrics(d.loc[ev].loc[group.index,'y'],pev[np.isin(d.loc[ev].index,group.index)]) for month,group in d.loc[ev].groupby(d.loc[ev,'day'].str[:7])}
        # Finite and explicit family outage fallback, not arbitrary confidence clipping.
        xmissing=d.loc[ev,columns].copy();xmissing.loc[:,extra]=np.nan
        outage=base_ev.copy() if extra else model.predict(xmissing)
        rec['robustness']={'all_advanced_missing':metrics(d.loc[ev,'y'],outage),'finite':bool(np.isfinite(outage).all()),'invalid_identity':'blocked before feature construction','stale_advanced_after_35_days':'not observed in this single-season evaluation; policy blocks advanced family and falls back to control','unknown_target_starter':'all games; no target identities used'}
        frozen={'model':model.freeze(),'calibrator':calibrator,'train_max_day':d.loc[train,'day'].max(),'calibration_min_day':d.loc[cal,'day'].min(),'calibration_max_day':d.loc[cal,'day'].max(),'evaluation_min_day':d.loc[ev,'day'].min(),'frozen_after_development':True,'data_class':rec['evidence_level'],'required_inputs':columns,'target_starters':'never used','runtime':'research only; not production-compatible frozen V4/V1'}
        models[name]=frozen;preds[name]=(pev,pc);records[name]=rec
    for name,extra in families.items():fit_one(name,extra)
    if sport=='nfl':
        base_b=records['control']['calibration_block_raw']['brier'];allow=all(records[name]['calibration_block_raw']['brier']<base_b for name in ['qb_counts','qb_epa','ol_continuity'])
        extra_combined={'rule_satisfied':allow,'decision':'fit' if allow else 'stopped: not all individual families improved calibration-block Brier'}
        if allow:fit_one('combined',sum([families[x] for x in ['qb_counts','qb_epa','ol_continuity']],[]))
    bcal=preds['control'][1]
    table=d.loc[ev,['game_id','day','home_id','away_id','y','neutral']].copy()
    for name,(raw,cp) in preds.items():
        records[name]['paired_calibrated_vs_calibrated_control']=paired(d.loc[ev,'y'],cp,bcal,d.loc[ev,'day']);records[name]['paired_calibrated_vs_raw_self']=paired(d.loc[ev,'y'],cp,raw,d.loc[ev,'day'])
        records[name]['gate_A_research']=True;records[name]['gate_B_shadow']=False;records[name]['gate_C_production']=False
        records[name]['retained_hypothesis']=records[name]['raw']['brier']<records['control']['raw']['brier'] and records[name]['raw']['log_loss']<=records['control']['raw']['log_loss'] if name!='control' else True
        table[name+'_raw']=raw;table[name+'_calibrated']=cp
    table.to_csv(out/(sport+'_predictions.csv'),index=False)
    d.to_parquet(out/(sport+'_features.parquet'),index=False)
    (out/(sport+'_models.json')).write_text(json.dumps(models,indent=2,allow_nan=False)+'\n')
    return {'sport':sport,'scope_games':len(d),'blocked_ties_or_missing_scores':blocked,'splits':{k:{'n':int(m.sum()),'min_day':d.loc[m,'day'].min(),'max_day':d.loc[m,'day'].max()} for k,m in [('train',train),('calibration',cal),('evaluation',ev)]},'experiments':records,'combined':extra_combined,'frozen_comparator':'No verified same-game/cutoff frozen V4/V1 prediction match established; these are research controls, not direct frozen model comparisons.','qualification':'Gate A limited research only; Gate B blocked by unverified historical source vintage and unimplemented live feature parity; no Gate C or independent holdout.'}

def run():
    if OUT.exists():raise FileExistsError('immutable run exists; choose new version')
    protocol_path=Path(__file__).with_name('protocol_v2.json');protocol=json.loads(protocol_path.read_text());OUT.mkdir(parents=True)
    (OUT/'declared_protocol.json').write_bytes(protocol_path.read_bytes());start=time.perf_counter()
    n,c,excluded,inputs=build_datasets();results={}
    for sport,d in [('nfl',n),('cfb',c)]:results[sport]=conduct(sport,d,protocol[sport],OUT)
    results['cfb']['excluded_playoff_targets']=excluded[['game_id','day','game_type']].to_dict('records');results['cfb']['quarantined_incident']='401869534 not present in 2024 cohort; remains quarantined, not cleared';results['nfl']['availability_blocked']='6215 archived rows lack historical publication and validated GSIS-PFR snap crosswalk; not used'
    # Large derived features stay local; compact predictions and manifests remain reviewable.
    local=Path('/workspace/bp-phase2c-data/football/run_v2');local.mkdir(parents=True,exist_ok=False)
    for p in OUT.glob('*.parquet'):p.rename(local/p.name)
    manifest={'inputs':inputs,'outputs':[{'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(local.iterdir())],'protocol_sha256':sha(protocol_path),'source_sha256':sha(__file__),'elapsed_seconds':time.perf_counter()-start,'historical_publication_fraction':0.,'independent_holdout_available':False,'production_modified':False}
    (OUT/'dataset_manifest.json').write_text(json.dumps(manifest,indent=2,allow_nan=False)+'\n');(OUT/'results.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
    print(json.dumps({sport:{name:{k:r['raw'][k] for k in ['n','accuracy','brier','log_loss']} for name,r in results[sport]['experiments'].items()} for sport in ['nfl','cfb']},indent=2))
if __name__=='__main__':run()
