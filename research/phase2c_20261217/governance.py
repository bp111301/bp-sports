"""Append-only research receipts and disabled prospective ledger contracts."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,math,os


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def digest(value):return hashlib.sha256(canonical(value)).hexdigest()


def write_once(path,value):
    """Exclusive publication: a different or identical rerun cannot replace a receipt."""
    raw=canonical(value)+b'\n';path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    return hashlib.sha256(raw).hexdigest()


def assert_separate_windows(train,calibration,evaluation):
    def aware(s):
        t=datetime.fromisoformat(s.replace('Z','+00:00'))
        if t.utcoffset() is None:raise ValueError('aware timestamps required')
        return t.astimezone(timezone.utc)
    tr,ca,ev=([aware(s) for s in v] for v in [train,calibration,evaluation])
    if not all([tr,ca,ev]) or not(max(tr)<min(ca) and max(ca)<min(ev)):
        raise ValueError('training/calibration/evaluation overlap or are empty')
    return True


def freeze_bundle(root,spec,artifacts):
    """Lock supplied spec and exact existing artifact bytes; never claim eligibility."""
    root=Path(root)
    entries=[]
    for p in artifacts:
        p=Path(p)
        if not p.is_file():raise ValueError('artifact missing')
        entries.append({'path':str(p.resolve()),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
    body={'schema':'phase2c-research-freeze-v1','spec':spec,'spec_sha256':digest(spec),'artifacts':entries,'production_promotion':False,'shadow_activation':False}
    write_once(root/'freeze.json',body)
    return body


def verify_bundle(path):
    body=json.loads(Path(path).read_text())
    if body['spec_sha256']!=digest(body['spec']):raise ValueError('spec changed')
    for entry in body['artifacts']:
        if hashlib.sha256(Path(entry['path']).read_bytes()).hexdigest()!=entry['sha256']:raise ValueError('artifact changed')
    return body


def paired_accuracy_sample(delta,q,alpha=.01,power=.8,design_effect=1):
    """Normal planning sensitivity; q assumed unless measured from paired predictions."""
    from statistics import NormalDist
    if not 0<delta<1 or not 0<q<=1 or delta>q or not 0<alpha<1 or not 0<power<1 or design_effect<1:
        return {'feasible':False,'n':None}
    z=NormalDist().inv_cdf(1-alpha/2)+NormalDist().inv_cdf(power)
    return {'feasible':True,'n':math.ceil(z*z*(q-delta*delta)/(delta*delta)*design_effect)}


def validate_shadow_record(record,now=None):
    """Check immutable ORIGINAL proposal; revisions append with explicit parent hash."""
    required={'model_version','game_id','sport','created_at','cutoff_at','kickoff_at','probability_home','input_manifest_sha256','kind','record_sha256'}
    if not required<=record.keys():raise ValueError('missing forecast contract fields')
    def parse(s):
        t=datetime.fromisoformat(s.replace('Z','+00:00'))
        if t.utcoffset() is None:raise ValueError('naive forecast clock')
        return t
    created,cutoff,kickoff=map(parse,[record['created_at'],record['cutoff_at'],record['kickoff_at']])
    if not created<=cutoff<kickoff:raise ValueError('forecast must be created before cutoff and kickoff')
    if now and created>now:raise ValueError('future creation clock')
    p=record['probability_home']
    if isinstance(p,bool) or not isinstance(p,(float,int)) or not math.isfinite(p) or not 0<p<1:raise ValueError('invalid probability')
    for key in ['game_id','sport','model_version']:
        if not isinstance(record[key],str) or not record[key].strip():raise ValueError('unknown identity')
    if record['sport'] not in ['NHL','NBA','NFL','CFB','CBB']:raise ValueError('unsupported sport')
    for key in ['input_manifest_sha256','record_sha256']:
        if not isinstance(record[key],str) or len(record[key])!=64 or any(c not in '0123456789abcdef' for c in record[key]):raise ValueError('invalid hash')
    if record['kind'] not in ['original','pregame_revision']:raise ValueError('invalid record type')
    if record['kind']=='pregame_revision' and not record.get('previous_record_sha256'):raise ValueError('revision parent required')
    if record['record_sha256']!=digest({k:v for k,v in record.items() if k!='record_sha256'}):raise ValueError('record hash mismatch')
    return True
