"""Read-only frozen NHL bundle replay, uncertainty and presentation; no refitting."""
from pathlib import Path
import json,hashlib,time,math,pickle
import numpy as np
import pandas as pd
from research.phase2c_20261217.nhl_research import EV,LOCAL,dump,sha,SHOTCOLS

def frozen_probability(bundle,frame):
    b=bundle['weights'];x=frame[b['features']].to_numpy(dtype=float);missing=np.isnan(x);med=np.asarray(b['imputation_medians']);x=np.where(missing,med,x)
    ix=b['missing_indicator_columns']
    if ix:x=np.column_stack([x,missing[:,ix].astype(float)])
    x=(x-np.asarray(b['mean']))/np.asarray(b['scale']);z=x@np.asarray(b['coef'])[0]+b['intercept'][0]
    return 1/(1+np.exp(-z))

def wilson(k,n,z=1.9599639845):
    p=k/n;den=1+z*z/n;center=(p+z*z/(2*n))/den;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [center-half,center+half]

def run():
    t=json.loads((EV/'team_results.json').read_text());s=json.loads((EV/'shot_results.json').read_text());f=pd.read_parquet(LOCAL/'pregame.parquet');pred=pd.read_csv(EV/'team_predictions.csv');e=pred.split.eq('evaluation');out={};specs=[]
    for name,result in t['models'].items():
        entry={'accuracy_wilson_95ci':wilson(result['evaluation']['wins'],result['evaluation']['n']),'warning':'Wilson assumes independent games; paired week intervals separately account partly for dependence; only five evaluation weeks'}
        p=EV/(name+'_bundle.json')
        if p.exists():
            b=json.loads(p.read_text());start=time.perf_counter();pr=frozen_probability(b,f);duration=time.perf_counter()-start;assert np.max(np.abs(pr-pred[name]))<1e-12
            entry.update(bundle_replay_max_abs_error=float(np.max(np.abs(pr-pred[name]))),inference_batch_seconds=duration,inference_seconds_per_game=duration/len(f))
            specs.append({'candidate_id':'nhl-phase2c-v4-'+name,'bundle_path':str(p.relative_to(Path(__file__).resolve().parents[2])),'bundle_sha256':sha(p),'protocol_sha256':sha(Path(__file__).with_name('nhl_protocol_v3.json')),'frozen':True,'evidence_level':'L2 constrained reconstructed development; never L3','research_gate_A':True,'shadow_gate_B':False,'production_gate_C':False,'why_no_shadow':'Limited exposed prefix, current-vintage raw source, rights unresolved, no independently replayed live source features/24h cutoff contracts. Calibration unstable. No scheduled activation.'})
        out[name]=entry
    shots=pd.read_parquet(LOCAL/'shots_with_predictions.parquet');test=shots.date.ge('2024-11-01');tr=shots.date.lt('2024-10-20');y=shots.loc[test,'goal'].to_numpy();constant=shots.loc[tr,'goal'].mean();shotunc={}
    for name in ['shot_logistic','shot_nonlinear']:
        # Own local trusted pickle only; no remote pickle/data deserialization.
        with (LOCAL/(name+'.pkl')).open('rb') as h:model=pickle.load(h)
        start=time.perf_counter();p=model.predict_proba(shots.loc[test,SHOTCOLS])[:,1];elapsed=time.perf_counter()-start
        g=pd.DataFrame({'game_id':shots.loc[test,'game_id'],'n':1,'brier_reduction':(constant-y)**2-(p-y)**2,'log_loss_reduction':-(y*np.log(constant)+(1-y)*np.log(1-constant))+(y*np.log(p)+(1-y)*np.log(1-p))}).groupby('game_id').sum();rng=np.random.default_rng(23617);arr=g.to_numpy();boots=[]
        for _ in range(1000):
            q=arr[rng.integers(0,len(g),len(g))].sum(axis=0);boots.append((q[1]/q[0],q[2]/q[0]))
        shotunc[name]={'game_cluster_bootstrap_1000':{'brier_reduction_95ci':np.quantile(np.array(boots)[:,0],[.025,.975]).tolist(),'log_loss_reduction_95ci':np.quantile(np.array(boots)[:,1],[.025,.975]).tolist(),'games':len(g)},'inference_seconds_per_shot':elapsed/len(y),'qualifier':'Conditional shot target; repeated shooter/teams not fully independent. Historical event vintages unverified. No all-attempt xG/GSAx or prospective claim.'}
    dump(EV/'supplement.json',{'team':out,'shot':shotunc,'guard_day_games':int(pred.split.eq('embargo').sum()),'raw_vs_calibrated_choice':'Both reported; calibrators failed to improve team results and are rejected for live use; no refitting/search','source_day_embargo':'statistics from date <= target UTC date -2; learner train/calibration blocks separated by one full guard UTC day','cutoff_precision':'scheduled start in retrospective archive; no original publication evidence'})
    dump(EV/'candidate_specifications.json',{'canonical_version':'nhl-phase2c-v4','candidates':specs,'identity_note':'Canonical independent ID is versioned path plus SHA; older internal bundle labels carried v2 text from partial runs and must not be used alone as artifact identity','no_production_files_written':True})
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axs=plt.subplots(1,2,figsize=(10,4))
    for name in ['rating_control','shot_quality','team_goalie']:
        for ax,key in zip(axs,['evaluation','evaluation_calibrated']):
            bins=t['models'][name][key]['reliability'];ax.plot([b['mean_p'] for b in bins],[b['home_win_rate'] for b in bins],marker='o',label=name)
    for ax,label in zip(axs,['Raw','Separate Platt calibration']):ax.plot([0,1],[0,1],ls='--',c='gray');ax.set(title=label,xlabel='Mean predicted home win probability',ylabel='Observed home win frequency',xlim=(0,1),ylim=(0,1));ax.legend(fontsize=7)
    fig.suptitle('NHL v4: 174 exposed development games; sparse reliability bins')
    fig.tight_layout();fig.savefig(EV/'reliability.svg');plt.close(fig)
    print(json.dumps({'frozen_bundle_replay':'all models match within 1e-12','guard_games':int(pred.split.eq('embargo').sum()),'candidate_specs':len(specs),'supplement_written':True},indent=2))
if __name__=='__main__':run()
