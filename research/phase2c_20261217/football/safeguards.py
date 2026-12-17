"""Research inference guard; never imports production forecasting code."""
import numpy as np

def guarded_prediction(model,frame,control_probability,advanced_columns,*,history_age_days=None,identity_valid=None):
    n=len(frame);control=np.asarray(control_probability,float)
    if control.shape!=(n,) or not np.isfinite(control).all() or ((control<0)|(control>1)).any():raise ValueError('invalid matched control')
    valid=np.ones(n,bool) if identity_valid is None else np.asarray(identity_valid,bool)
    age=np.zeros(n) if history_age_days is None else np.asarray(history_age_days,float)
    if valid.shape!=(n,) or age.shape!=(n,):raise ValueError('unaligned guard')
    missing=frame[advanced_columns].isna().all(axis=1).to_numpy() if advanced_columns else np.zeros(n,bool)
    stale=~np.isfinite(age)|(age>35);fallback=valid&(missing|stale)
    predict=valid&~fallback;out=np.full(n,np.nan);reason=np.full(n,'invalid_identity',object)
    if predict.any():out[predict]=model.predict(frame.loc[predict]);reason[predict]='advanced'
    out[fallback]=control[fallback];reason[fallback]=np.where(stale[fallback],'stale_control','missing_control')
    return out,reason
