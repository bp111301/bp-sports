"""Read-only reproduction, lag and bounded guard audit for football v2."""
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
from scipy.special import expit
from .research import OUT,CACHE,BASE,calibrate
from .safeguards import guarded_prediction

class Replay:
    def __init__(self,bundle):self.bundle=bundle;self.columns=bundle['columns']
    def predict(self,frame):
        b=self.bundle;x=frame[self.columns].to_numpy(float);missing=np.isnan(x);x=np.where(missing,np.asarray(b['imputation_statistics']),x)
        if b['missing_indicator_columns']:x=np.column_stack([x,missing[:,b['missing_indicator_columns']].astype(float)])
        x=(x-np.asarray(b['scaler_mean']))/np.asarray(b['scaler_scale'])
        return expit(x@np.asarray(b['coef'])+b['intercept'])

def run():
    result={'version':'football-audit-v1','run':'run_v2','source_clock_note':'NFL game day is date-only, not exact kickoff; minimum date separation>=2 proves at least24h only under the declared date reconstruction. CFB aware source event clocks are not publication clocks.','guard_scope':'bounded synthetic missing/stale/invalid tests on real feature rows; not live verification','sports':{}}
    for sport in ['nfl','cfb']:
        f=pd.read_parquet('/workspace/bp-phase2c-data/football/run_v2/'+sport+'_features.parquet');p=pd.read_csv(OUT/(sport+'_predictions.csv'),dtype={'game_id':str});f=f.set_index('game_id').loc[p.game_id].reset_index();bundles=json.loads((OUT/(sport+'_models.json')).read_text());d={}
        for name,b in bundles.items():
            model=Replay(b['model']);raw=model.predict(f);extra=[c for c in model.columns if c not in BASE]
            if extra:raw=np.where(f[extra].isna().all(axis=1),p.control_raw,raw)
            assert np.allclose(raw,p[name+'_raw'],atol=1e-12);assert np.allclose(calibrate(raw,b['calibrator']),p[name+'_calibrated'],atol=1e-12)
            fp=f.iloc[:4].copy()
            if extra:
                fp.loc[fp.index[0],extra]=np.nan
                guard,reasons=guarded_prediction(model,fp,p.control_raw.iloc[:4],extra,history_age_days=[0,36,0,0],identity_valid=[True,True,False,True]);assert guard[0]==p.control_raw.iloc[0] and guard[1]==p.control_raw.iloc[1] and np.isnan(guard[2]) and np.isfinite(guard[3]);d[name]={'predictions_replayed':len(p),'raw_calibrated_replay_pass':True,'guard_reasons':reasons.tolist(),'finite_for_valid_inputs':True,'invalid_identity_blocked':True}
            else:d[name]={'predictions_replayed':len(p),'raw_calibrated_replay_pass':True}
        if sport=='nfl':
            feature=pd.read_parquet(CACHE/'features_v4/nfl_pregame.parquet');lags=(pd.to_datetime(feature.event_date,utc=True)-pd.to_datetime(feature.source_history_max_date,utc=True)).dt.total_seconds()/3600
        else:
            feature=pd.read_parquet(CACHE/'cfb_advanced_v2/team_qb_prior3.parquet');lags=(pd.to_datetime(feature.event_time,utc=True)-pd.to_datetime(feature.source_history_max_time,utc=True)).dt.total_seconds()/3600
        minimum=float(lags.min());assert minimum>=24
        ratelags=(pd.to_datetime(f.day)-pd.to_datetime(f.history_max_day)).dt.days.min();assert ratelags>=2
        result['sports'][sport]={'advanced_history_minimum_hours':minimum,'rating_history_minimum_calendar_days_evaluation':int(ratelags),'models':d}
    target=OUT/'independent_audit_v1.json'
    if target.exists():raise FileExistsError('immutable audit exists')
    target.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':run()
