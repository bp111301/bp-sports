"""Read-only calculations from pinned Git objects. Writes only this audit directory."""
import csv, io, json, math, subprocess, hashlib
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'reports/bp_sports_2_0_phase2';EV=OUT/'evidence'/'updated_baselines_v2'
if EV.exists(): raise SystemExit('Published baseline output already exists; choose a new version')
EV.mkdir(parents=True)
NOW=pd.Timestamp(json.loads((OUT/'evidence'/'preservation_baseline.json').read_text())['captured_at_utc'])
BRANCHES=['main','nba-v1-research','nba-v2-challenger','nhl-v1-research','cbb-v1-research','cbb-v2-challenger']
REFS=json.loads((OUT/'evidence'/'pinned_refs.json').read_text())
MANIFEST={}
def blob(branch,path):
 raw=subprocess.check_output(['git','show',REFS[branch]+':'+path],cwd=ROOT)
 MANIFEST[branch+':'+path]={'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
 return raw

def read(branch,path):
 raw=blob(branch,path);s=raw.decode()
 if path.endswith('.csv'):return list(csv.DictReader(io.StringIO(s)))
 if path.endswith('.jsonl'):return [json.loads(l) for l in s.splitlines() if l]
 return json.loads(s)

def stamp(x):return pd.to_datetime(x,utc=True,errors='coerce')
def num(x):
 try:return float(x)
 except (TypeError,ValueError):return float('nan')
def yes(x):return str(x).lower() in ('true','1','1.0')
ROWS=[];RAW={};INTEGRITY={};PAIRS={}
NFL_STARTS={}
provider_file=ROOT/'research/phase2_20261216/audit_inputs/nfl.csv'
if provider_file.exists():
 for r in pd.read_csv(provider_file).to_dict('records'):
  if r.get('season')!=2026:continue
  try:NFL_STARTS[r['game_id']]=pd.Timestamp(str(r['gameday'])+' '+str(r['gametime'])).tz_localize('America/New_York').tz_convert('UTC').isoformat()
  except (ValueError,TypeError):pass

def add(model,sport,r,p=None,y=None,start=None,created=None):
 p=num(r.get('home_win_prob') if p is None else p);gid=str(r['game_id'])
 y=num(r.get('actual_home_win') if y is None else y)
 start_value=start or r.get('actual_start_time_utc') or r.get('verified_start_time_utc') or r.get('start_time_utc') or r.get('schedule_kickoff_utc') or r.get('kickoff_utc') or ''
 if sport=='NFL' and pd.isna(stamp(start_value)):start_value=NFL_STARTS.get(gid,'')
 if y not in (0,1):y=None
 ROWS.append(dict(model=model,sport=sport,game_id=gid,home=str(r.get('home_team')),away=str(r.get('away_team')),
  p=p,y=y,start=str(start_value),
  created=str(created or r.get('created_at_utc') or r.get('snapshot_created_utc') or r.get('captured_at_utc') or ''),
  bundle=r.get('bundle_sha256',r.get('model_version','unspecified'))))

nfl=read('main','data/ledger/prediction_ledger.csv');RAW['nfl']=nfl
nfl_by=defaultdict(list)
for r in nfl:nfl_by[r['game_id']].append(r)
for gid,rows in nfl_by.items():
 r=min(rows,key=lambda x:x['captured_at_utc']);h,a=num(r.get('actual_home_score')),num(r.get('actual_away_score'))
 final=r.get('settlement_status')=='final' and math.isfinite(h+a) and h!=a
 y=int(h>a) if final else None
 p=num(r['v4_adjusted_confidence']);p=p if r['v4_pick']==r['home_team'] else 1-p
 add('NFL V4 first','NFL',r,p,y,created=r['captured_at_utc'])
 core=num(r['v4_core_confidence']);core=core if r['v4_pick']==r['home_team'] else 1-core
 add('NFL V4 core first','NFL',r,core,y,created=r['captured_at_utc'])
 p=num(r['v3_confidence']);p=p if r['v3_pick']==r['home_team'] else 1-p
 add('NFL V3 paired legacy','NFL',r,p,y,created=r['captured_at_utc'])
for gid,group in nfl_by.items():
 cutoff=stamp(NFL_STARTS.get(gid))
 eligible=[r for r in group if pd.notna(cutoff) and stamp(r['captured_at_utc'])<cutoff and stamp(r['captured_at_utc'])<=NOW]
 if not eligible:continue
 r=max(eligible,key=lambda x:x['captured_at_utc'])
 h,a=num(r.get('actual_home_score')),num(r.get('actual_away_score'))
 y=int(h>a) if r.get('settlement_status')=='final' and math.isfinite(h+a) and h!=a else None
 probability=num(r['v4_adjusted_confidence'])
 add('NFL final saved ledger','NFL',r,p=probability if r['v4_pick']==r['home_team'] else 1-probability,y=y,start=cutoff.isoformat(),created=r['captured_at_utc'])
cfb=read('main','data/cfb/ledger/prediction_ledger.csv');RAW['cfb']=cfb
for r in cfb:
 y=int(r['actual_winner']==r['home_team']) if r.get('actual_winner') in (r['home_team'],r['away_team']) and r.get('correct') not in ('',None) else None
 add('CFB V1 first','CFB',r,y=y)
shadow=read('main','data/cfb/v2_shadow/verified_prediction_ledger.csv')
for r in shadow:add('CFB Candidate B','CFB',r,y=int(r['actual_winner']==r['home_team']) if yes(r.get('settled')) and r.get('actual_winner') in (r['home_team'],r['away_team']) else None)
basepred=read('nba-v1-research','data/nba/prospective/predictions.jsonl');baseres=read('nba-v1-research','data/nba/prospective/results.jsonl');results={str(r['game_id']):r for r in baseres};RAW['nba_base']=basepred
for r in basepred:add('NBA V1 team','NBA',{**r,**results.get(str(r['game_id']),{})})
basefeed=read('nba-v1-research','data/nba/prospective/dashboard.json');injury=read('nba-v2-challenger','data/nba/availability-shadow/primary.json')
import sys
sys.path.insert(0,str(ROOT))
from nba_primary import merge
primary=merge(basefeed,injury);RAW['nba_primary']=primary['predictions']
for r in primary['predictions']:add('NBA displayed primary','NBA',r)
npred=read('nba-v2-challenger','data/nba/availability-shadow/predictions.jsonl');nres=read('nba-v2-challenger','data/nba/availability-shadow/results.jsonl');nresult={str(r['game_id']):r for r in nres};RAW['nba_shadow']=npred
for r in npred:
 for side,field in [('availability','candidate_probability'),('paired control','control_probability')]:add('NBA '+side,'NBA',{**r,**nresult.get(str(r['game_id']),{})},p=r[field])
nhl=read('nhl-v1-research','data/nhl/v2_research/prediction_ledger.csv');RAW['nhl']=nhl
for r in nhl:add('NHL '+r['candidate'],'NHL',r,y=r.get('actual_home_win') if r['status']=='settled' else None)
goalie=read('nhl-v1-research','data/nhl/goalie_experiment/paired_ledger.jsonl');RAW['goalie']=goalie
for r in goalie:
 for side,p in r['probabilities'].items():add('NHL goalie '+side,'NHL',r,p=p,y=r.get('actual_home_win') if r['status']=='settled' else None)
cbb=read('cbb-v1-research','data/cbb/prospective/prediction_ledger.json');RAW['cbb']=cbb
for r in cbb:add('CBB V1 candidate','CBB',r,y=r.get('actual_home_win') if r['status']=='settled' else None)
cbb2=read('cbb-v2-challenger','data/cbb/shadow/paired_ledger.json');RAW['cbb_shadow']=cbb2
for pair in cbb2:
 for side in ('control','challenger'):
  r=pair[side];add('CBB paired '+side,'CBB',r,y=r.get('actual_home_win') if r['status']=='settled' else None)
conf=read('main','data/confidence_shadow_20261029/forecasts.jsonl');cres=read('main','data/confidence_shadow_20261029/settlements.jsonl');cresults={r['forecast_key']:r for r in cres};RAW['confidence_shadow']=conf
for r in conf:
 for side in ('reference','challenger'):add(r['sport'].upper()+' confidence '+side,r['sport'].upper(),r,p=r[side+'_home_win_prob'],y=cresults.get(r['forecast_key'],{}).get('actual_home_win'),created=r['captured_at_utc'])

D=pd.DataFrame(ROWS);D['start_dt']=pd.to_datetime(D.start,utc=True,format='mixed',errors='coerce');D['created_dt']=pd.to_datetime(D.created,utc=True,format='mixed',errors='coerce');D['valid_p']=D.p.between(0,1)&np.isfinite(D.p)
D['eligible']=D.valid_p & D.created_dt.notna() & D.created_dt.le(NOW) & (D.start_dt.isna()|D.created_dt.lt(D.start_dt))
D['scored']=D.y.isin([0,1])&D.eligible;D['correct']=(D.p.ge(.5)==D.y)

def metric(frame):
 f=frame[frame.scored];n=len(f);w=int(f.correct.sum());p=f.p.clip(1e-15,1-1e-15);y=f.y.astype(float)
 z=1.959963984540054
 center=(w/n+z*z/(2*n))/(1+z*z/n) if n else None
 half=z*math.sqrt(w/n*(1-w/n)/n+z*z/(4*n*n))/(1+z*z/n) if n else None
 return dict(ci95=[center-half,center+half] if n else None,total=len(frame),graded=n,wins=w,losses=n-w,pending=int(frame.y.isna().sum()),excluded=int((~frame.eligible).sum()),accuracy=w/n if n else None,brier=float(((p-y)**2).mean()) if n else None,log_loss=float(-(y*np.log(p)+(1-y)*np.log(1-p)).mean()) if n else None,mean_confidence=float(np.maximum(p,1-p).mean()) if n else None,always_home_accuracy=float(y.mean()) if n else None,always_away_accuracy=float(1-y.mean()) if n else None,coin_brier=.25,coin_log_loss=math.log(2))

PRIMARY={'NFL':'NFL V4 first','CFB':'CFB V1 first','NBA':'NBA displayed primary','NHL':'NHL reference_control','CBB':'CBB V1 candidate'}
performance={model:metric(g) for model,g in D.groupby('model')}
original={'NFL':(95,46,.2097,.6058),'CFB':(346,158,.2089,.6067),'NBA':(230,125,.2215,.6346),'NHL':(285,200,.2729,.9404),'CBB':(1318,527,.1863,.5488)}
rows=[]
for sport,model in PRIMARY.items():
 m=performance[model];w,l,b,ll=original[sport]
 rows.append({'sport':sport,'model':model,'original_audit_wins':w,'original_audit_losses':l,'original_audit_accuracy':w/(w+l),'original_audit_brier':b,'original_audit_log_loss':ll,**m})
D.drop(columns=['start_dt','created_dt']).to_csv(EV/'normalized_forecasts.csv',index=False)
pd.DataFrame(rows).to_csv(EV/'baseline_comparison.csv',index=False)
for name,value in [('performance.json',performance),('primary.json',rows),('source_manifest.json',MANIFEST),('refs.json',REFS)]:
 (EV/name).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')
print(pd.DataFrame(rows)[['sport','graded','wins','losses','accuracy','brier','log_loss']].to_string(index=False))
