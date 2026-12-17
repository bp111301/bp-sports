"""Read-only compact review validation; never downloads or generates predictions."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];E=ROOT/'reports/bp_sports_2_0_phase2d/evidence'
def run():
 checks=[];errors=[];cache={}
 def visit(obj,origin):
  if isinstance(obj,dict):
   expected=obj.get('sha256',obj.get('payload_sha256'))
   path=next((obj.get(k) for k in ['local_path','raw_path','path'] if isinstance(obj.get(k),str)),None)
   if isinstance(expected,str) and len(expected)==64 and path:
    p=Path(path);p=p if p.is_absolute() else ROOT/p
    try:
     if str(p) not in cache:cache[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
     if cache[str(p)]!=expected:raise ValueError('hash mismatch')
     checks.append({'origin':origin,'path':str(p),'sha256':expected})
    except Exception as exc:errors.append({'origin':origin,'path':str(p),'error':str(exc)})
   for v in obj.values():visit(v,origin)
  elif isinstance(obj,list):
   for v in obj:visit(v,origin)
 json_count=0
 for p in sorted(E.rglob('*.json')):
  if p.name in ['review_integrity_v1.json','artifact_catalog.json','share_archive_validation.json']:continue
  try:
   d=json.loads(p.read_text(),parse_constant=lambda s:(_ for _ in ()).throw(ValueError('nonstandard JSON '+s)));json_count+=1
   # Remote branch snapshots use git object namespaces, not local relative paths.
   # Their dedicated preservation verifier already checks exact refs and originals.
   if 'preservation' not in p.relative_to(E).parts:visit(d,str(p.relative_to(ROOT)))
  except Exception as exc:errors.append({'origin':str(p),'error':str(exc)})
 from research.phase2d_20261217.preservation import inherited_check
 from research.phase2d_20261217.evaluation import validate_protocol
 inherited=inherited_check()
 try:validate_protocol(json.loads((E/'evaluation/protocol_v2.json').read_text()))
 except Exception as exc:errors.append({'origin':'protocol_v2','error':str(exc)})
 config=ROOT/'research/phase2d_20261217/operations/collection.disabled.yml';text=config.read_text()
 if config.parent==ROOT/'.github/workflows' or '\nenabled: false' not in text or '\nentrypoint: null' not in text:errors.append({'error':'activation config invariant'})
 result={'passed':not errors and inherited['passed'],'json_files_parsed':json_count,'explicit_local_hash_references_checked':len(checks),'unique_files_checked':len(cache),'checks':checks,'errors':errors,'inherited_tree':inherited,'remote_preservation_scope':'Dedicated fresh six-ref verifier; remote paths not reinterpreted as local files.','no_prediction_or_acquisition_calls':True}
 with (E/'review_integrity_v1.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps({k:v for k,v in result.items() if k!='checks'},indent=2));return result['passed']
if __name__=='__main__':raise SystemExit(0 if run() else 1)
