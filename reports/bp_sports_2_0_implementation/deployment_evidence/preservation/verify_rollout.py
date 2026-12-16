"""Read-only six-branch preservation snapshots; no checkout/data writes.
Usage: python <this-file> baseline|after [--baseline PATH]
Fetch remote refs separately immediately before each invocation.
"""
import argparse,hashlib,importlib.util,json,subprocess
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
spec=importlib.util.spec_from_file_location('preservation',ROOT/'pipeline/verify_preservation.py')
guard=importlib.util.module_from_spec(spec);spec.loader.exec_module(guard)
BRANCHES=['main','nba-v1-research','nba-v2-challenger','nhl-v1-research','cbb-v1-research','cbb-v2-challenger']
EXTRA={
 'data/nba/availability-shadow/predictions.jsonl':(('game_id',),set()),
 'data/nba/availability-shadow/results.jsonl':(('game_id',),set()),
 'data/cbb/shadow/paired_ledger.json':(('game_id',),set()),
}
APPEND_ONLY=['data/cfb/input_receipts/observations.jsonl','data/nhl/goalie_capture/observations.jsonl',
 'data/confidence_shadow_20261029/forecasts.jsonl','data/confidence_shadow_20261029/settlements.jsonl']
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(ref,path):return git('show',f'{ref}:{path}')
def frozen(path):return path.startswith(('model/','versioned_runs/')) or (path.startswith('research/') and '/results/' in path)
def projected(path,rows):
 if path=='data/cbb/shadow/paired_ledger.json':
  mutable=guard.RULES['data/cbb/prospective/prediction_ledger.json'][1]
  return [{**row,**{side:{k:v for k,v in row[side].items() if k not in mutable} for side in ('control','challenger')}} for row in rows]
 return rows

def snapshot():
 result={'captured_at_utc':datetime.now(timezone.utc).isoformat(),'branches':{}}
 for branch in BRANCHES:
  ref=git('rev-parse',f'origin/{branch}').decode().strip()
  tree={line.split('\t',1)[1]:line.split()[2] for line in git('ls-tree','-r',ref).decode().splitlines() if '\t' in line}
  artifacts={p:{'git_blob':oid,'sha256':sha(blob(ref,p))} for p,oid in tree.items() if frozen(p)}
  ledgers={}
  for path,(keys,mutable) in {**guard.RULES,**EXTRA}.items():
   if path not in tree:continue
   raw=blob(ref,path);rows=projected(path,guard.records(path,raw.decode()))
   guard.verify_rows(rows,rows,keys,mutable)
   immutable=[{k:v for k,v in r.items() if k not in mutable} for r in rows]
   ledgers[path]={'rows':len(rows),'blob_sha256':sha(raw),'immutable_sha256':sha(json.dumps(immutable,sort_keys=True,separators=(',',':')).encode())}
  append={p:{'bytes':len(blob(ref,p)),'sha256':sha(blob(ref,p))} for p in APPEND_ONLY if p in tree}
  result['branches'][branch]={'ref':ref,'frozen_artifacts':artifacts,'ledgers':ledgers,'append_only':append}
 return result

def compare(before,after):
 errors=[];checks=[]
 for branch,old in before['branches'].items():
  new=after['branches'][branch]
  for path,entry in old['frozen_artifacts'].items():
   if new['frozen_artifacts'].get(path)!=entry:errors.append(f'{branch}: frozen artifact changed/removed: {path}')
  for path,entry in old['ledgers'].items():
   try:
    keys,mutable={**guard.RULES,**EXTRA}[path]
    a=projected(path,guard.records(path,blob(old['ref'],path).decode()));b=projected(path,guard.records(path,blob(new['ref'],path).decode()))
    guard.verify_rows(a,b,keys,mutable)
    checks.append({'branch':branch,'path':path,'original_rows':len(a),'current_rows':len(b),'preserved':True})
   except Exception as e:errors.append(f'{branch}:{path}: {e}')
  for path,entry in old['append_only'].items():
   try:
    raw=blob(new['ref'],path)
    if len(raw)<entry['bytes'] or sha(raw[:entry['bytes']])!=entry['sha256']:raise ValueError('original receipt bytes changed')
   except Exception as e:errors.append(f'{branch}:{path}: {e}')
 return {'passed':not errors,'errors':errors,'ledger_checks':checks,
         'frozen_artifacts_checked':sum(len(x['frozen_artifacts']) for x in before['branches'].values())}

def main():
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['baseline','after']);p.add_argument('--baseline',type=Path,default=Path(__file__).with_name('baseline.json'));a=p.parse_args()
 value=snapshot();output=Path(__file__).with_name(a.mode+'.json')
 if a.mode=='after':value['comparison']=compare(json.loads(a.baseline.read_text()),value)
 elif output.exists():raise SystemExit('Baseline already exists; refusing to replace rollout evidence')
 output.write_text(json.dumps(value,indent=2)+'\n')
 print(json.dumps({'output':str(output),'refs':{b:r['ref'] for b,r in value['branches'].items()},'comparison':value.get('comparison')},indent=2))
 if value.get('comparison',{}).get('passed') is False:raise SystemExit(1)
if __name__=='__main__':main()
