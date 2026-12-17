"""Read-only validation of declared local source/feature payload hashes."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[2];EV=ROOT/'reports/bp_sports_2_0_phase2b/evidence'
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def validate():
    cache={};checks=[];errors=[]
    def visit(obj,origin):
        if isinstance(obj,dict):
            expected=obj.get('sha256',obj.get('payload_sha256'))
            path=next((obj.get(k) for k in ['local_path','raw_path','path'] if isinstance(obj.get(k),str)),None)
            if expected and path and len(str(expected))==64:
                p=Path(path);p=p if p.is_absolute() else ROOT/p
                try:
                    key=str(p)
                    if key not in cache:cache[key]=digest(p)
                    if cache[key]!=expected:raise ValueError('payload SHA256 mismatch')
                    checks.append({'evidence':origin,'path':str(p),'sha256':expected})
                except Exception as e:errors.append({'evidence':origin,'path':str(p),'error':str(e)})
            for v in obj.values():visit(v,origin)
        elif isinstance(obj,list):
            for v in obj:visit(v,origin)
    for f in sorted(EV.rglob('*.json')):
        if f.name in ['data_hash_validation.json','artifact_catalog.json','share_archive_validation.json']:continue
        try:visit(json.loads(f.read_text(),parse_constant=lambda s:(_ for _ in ()).throw(ValueError('nonstandard JSON '+s))),str(f.relative_to(ROOT)))
        except Exception as e:errors.append({'evidence':str(f),'error':str(e)})
    return {'passed':not errors,'declared_references_checked':len(checks),'unique_local_files_checked':len(cache),'checks':checks,'errors':errors,'note':'Only declared files with explicit hash/path are counted; source access/rights/PIT eligibility are separate gates. No payload mutation or network fetch.'}
if __name__=='__main__':
    result=validate();print(json.dumps(result,indent=2));raise SystemExit(0 if result['passed'] else 1)
