"""Read-only final hash/schema/test attestation; never runs experiments."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];E=ROOT/'reports/bp_sports_2_0_phase2c/evidence'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
 checks=[];errors=[];cache={}
 def visit(obj,origin):
  if isinstance(obj,dict):
   h=obj.get('sha256',obj.get('payload_sha256'))
   path=next((obj.get(k) for k in ['local_path','raw_path','path'] if isinstance(obj.get(k),str)),None)
   if isinstance(h,str) and len(h)==64 and path:
    p=Path(path);p=p if p.is_absolute() else ROOT/p
    try:
     if str(p) not in cache:cache[str(p)]=digest(p)
     if cache[str(p)]!=h:raise ValueError('hash mismatch')
     checks.append({'origin':origin,'path':str(p),'sha256':h})
    except Exception as e:errors.append({'origin':origin,'path':str(p),'error':str(e)})
   for v in obj.values():visit(v,origin)
  elif isinstance(obj,list):
   for v in obj:visit(v,origin)
 for p in sorted(E.rglob('*.json')):
  if p.name in ['review_integrity_v1.json','artifact_catalog.json','share_archive_validation.json']:continue
  try:visit(json.loads(p.read_text(),parse_constant=lambda s:(_ for _ in ()).throw(ValueError('nonstandard JSON '+s))),str(p.relative_to(ROOT)))
  except Exception as e:errors.append({'origin':str(p),'error':str(e)})
 from research.phase2c_20261217.preservation import inherited_check
 original=inherited_check()
 result={'passed':not errors and original['passed'],'explicit_hash_references_checked':len(checks),'unique_files_checked':len(cache),'checks':checks,'errors':errors,'inherited_tree':original,'scope':'Explicit local path/hash pairs and standard JSON only; model replay/source eligibility independently documented. No mutation or network.'}
 out=E/'review_integrity_v1.json'
 with out.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps({k:v for k,v in result.items() if k!='checks'},indent=2));return result['passed']
if __name__=='__main__':raise SystemExit(0 if run() else 1)
