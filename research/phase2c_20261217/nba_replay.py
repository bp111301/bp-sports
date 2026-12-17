"""Replay locked NBA JSON weights without refitting or fetching sources."""
import json
from pathlib import Path
import numpy as np
from scipy.special import expit

def replay(spec_path,frame):
 if {'home','away'}<=set(frame.columns):
  valid=frame.home.isin(range(1,31)) & frame.away.isin(range(1,31)) & frame.home.ne(frame.away)
  if not valid.all():raise ValueError('invalid canonical team identity')
 spec=json.loads(Path(spec_path).read_text());x=frame[spec['features']].to_numpy(dtype=float);missing=np.isnan(x)
 if np.isinf(x).any():raise ValueError('nonfinite source feature')
 stats=np.asarray(spec['imputation_statistics']);x=np.where(missing,stats,x);ind=missing[:,spec['missing_indicator_features']].astype(float);x=np.concatenate([x,ind],axis=1)
 x=(x-np.asarray(spec['scaler_mean']))/np.asarray(spec['scaler_scale']);logit=x@np.asarray(spec['coefficients'])+spec['intercept'];return expit(logit),expit(logit*spec['platt_coefficient']+spec['platt_intercept'])
