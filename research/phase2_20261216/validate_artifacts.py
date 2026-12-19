"""Read-only integrity checks for declared Phase2 artifacts and pinned sources."""
from pathlib import Path
import json,hashlib,subprocess
ROOT=Path(__file__).resolve().parents[2]

def validate():
    count=0;errors=[];manifests=[]
    files=[]
    for base in [ROOT/'research/phase2_20261216',ROOT/'reports/bp_sports_2_0_phase2/evidence/calibration']:
        files.extend(p for p in base.rglob('*.json') if p.name in ['manifest.json','artifact_manifest.json','artifacts.json','supplement_manifest.json','source_manifest.json','sources.json'])
    for path in sorted(files):
        value=json.loads(path.read_text());entries=[]
        if isinstance(value,dict) and all(isinstance(v,str) and len(v)==64 for v in value.values()):entries=[{'path':k,'sha256':v} for k,v in value.items()]
        elif isinstance(value,list):entries=[x for x in value if isinstance(x,dict) and x.get('sha256') and (x.get('path') or x.get('file'))]
        else:continue
        manifests.append(str(path.relative_to(ROOT)))
        for row in entries:
            item=row.get('path',row.get('file'))
            try:
                if row.get('ref'):raw=subprocess.check_output(['git','show',row['ref']+':'+item],cwd=ROOT)
                else:
                    p=Path(item)
                    if not p.is_absolute():p=(ROOT/item) if (ROOT/item).exists() and ('/' in item) else path.parent/item
                    raw=p.read_bytes()
                actual=hashlib.sha256(raw).hexdigest()
                if actual!=row['sha256']:raise ValueError('SHA256 mismatch')
                count+=1
            except Exception as exc:errors.append({'manifest':str(path.relative_to(ROOT)),'item':item,'error':str(exc)})
    return {'passed':not errors,'validated_declared_entries':count,'manifests':manifests,'errors':errors,'scope':'new Phase2 declared source/artifact manifests; legacy model preservation checked independently'}
if __name__=='__main__':
    value=validate();print(json.dumps(value,indent=2));raise SystemExit(0 if value['passed'] else 1)
