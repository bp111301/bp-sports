import importlib.util,json,hashlib,platform
from pathlib import Path
import numpy as np,pandas as pd,sklearn
s=importlib.util.spec_from_file_location('nhl',Path(__file__).with_name('run.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
p=Path(__file__).parent/'results/v3';d=pd.read_csv(p/'validation_predictions.csv.gz');diag=pd.read_csv(p/'reused_diagnostic_predictions.csv.gz');out=Path('reports/bp_sports_2_0_phase2/evidence/nhl');out.mkdir(exist_ok=True,parents=True)
buckets=[]
for name,g in d.groupby('candidate'):
 conf=np.maximum(g.probability,1-g.probability);correct=(g.probability.ge(.5)==g.home_win)
 for lo,hi in [(.5,.6),(.6,.7),(.7,.8),(.8,.9),(.9,1.01)]:
  z=(conf>=lo)&(conf<hi);buckets.append({'candidate':name,'range':[lo,hi],'n':int(sum(z)),'average_confidence':float(conf[z].mean()) if z.any() else None,'accuracy':float(correct[z].mean()) if z.any() else None})
(out/'calibration_buckets.json').write_text(json.dumps(buckets,indent=2)+'\n')
y=diag.home_win.to_numpy();q=diag.probability.to_numpy();control=diag.base_logistic.to_numpy()
model=m.LogisticRegression(C=1e6).fit(np.log(q/(1-q)).reshape(-1,1),y)
(out/'diagnostic_calibration.json').write_text(json.dumps({'interpretation':'descriptive diagnostic fit only, not applied to predictions','slope':float(model.coef_[0,0]),'intercept':float(model.intercept_[0]),'sample':len(y),'coin_baseline':{'accuracy':None,'expected_accuracy':.5,'brier':.25,'log_loss':float(np.log(2)),'warning':'Raw scores use >=0.5 deterministic home tie-break for coin. Do not interpret it as coin winner skill.'}},indent=2)+'\n')
ref=d[d.candidate.eq('base_logistic')].sort_values('game_id');sel=d[d.candidate.eq('platt_all_logistic')].sort_values('game_id');assert list(ref.game_id)==list(sel.game_id)
(out/'validation_uncertainty.json').write_text(json.dumps(m.paired(ref.home_win.to_numpy(),ref.probability.to_numpy(),sel.probability.to_numpy(),ref.date.to_numpy()),indent=2)+'\n')
(out/'code_runtime_receipt.json').write_text(json.dumps({'run_py_sha256':hashlib.sha256(Path(__file__).with_name('run.py').read_bytes()).hexdigest(),'python':platform.python_version(),'sklearn':sklearn.__version__,'numpy':np.__version__,'pandas':pd.__version__},indent=2)+'\n')
