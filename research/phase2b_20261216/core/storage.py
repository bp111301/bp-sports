"""Content-addressed raw bytes and append-only semantic observations, local only."""
from pathlib import Path
import sqlite3,hashlib,json
from dataclasses import asdict
from datetime import datetime,timezone
from .contracts import canonical,Observation

class RawStore:
    def __init__(self,root):self.root=Path(root);(self.root/'raw').mkdir(parents=True,exist_ok=True)
    def put(self,payload):
        digest=hashlib.sha256(payload).hexdigest();path=self.root/'raw'/digest[:2]/digest;path.parent.mkdir(exist_ok=True)
        if path.exists():
            if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError('raw store corruption')
        else:
            import tempfile,os
            with tempfile.NamedTemporaryFile(dir=path.parent,prefix='.incoming-',delete=False) as f:
                temporary=Path(f.name);f.write(payload);f.flush();os.fsync(f.fileno())
            try:
                try:os.link(temporary,path)
                except FileExistsError:
                    if path.read_bytes()!=payload:raise ValueError('raw collision/corruption')
            finally:temporary.unlink(missing_ok=True)
        return {'path':str(path),'sha256':digest,'bytes':len(payload)}

class CaptureStore:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        with sqlite3.connect(self.path) as db:
            tables={x[0] for x in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if 'observations' in tables and 'store_metadata' not in tables and db.execute('SELECT count(*) FROM observations').fetchone()[0]:raise ValueError('unknown legacy observation policy; explicit migration/new version required')
            db.execute('CREATE TABLE IF NOT EXISTS store_metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL)')
            row=db.execute("SELECT value FROM store_metadata WHERE key='semantic_policy'").fetchone()
            if row and row[0]!='phase2b-semantic-v2':raise ValueError('semantic store policy mismatch')
            if row is None:db.execute("INSERT INTO store_metadata VALUES('semantic_policy','phase2b-semantic-v2')")
            db.execute('CREATE TABLE IF NOT EXISTS observations(seq INTEGER PRIMARY KEY, observation_id TEXT UNIQUE NOT NULL, stream_key TEXT NOT NULL, semantic_hash TEXT NOT NULL, body TEXT NOT NULL)')
            db.execute('CREATE INDEX IF NOT EXISTS observation_stream ON observations(stream_key,seq)')
            db.execute("CREATE TRIGGER IF NOT EXISTS no_observation_update BEFORE UPDATE ON observations BEGIN SELECT RAISE(ABORT,'observations are immutable'); END")
            db.execute("CREATE TRIGGER IF NOT EXISTS no_observation_delete BEFORE DELETE ON observations BEGIN SELECT RAISE(ABORT,'observations are immutable'); END")
    def record(self,observation):
        observation.validate();body=observation.to_dict()
        if not body['provider_entity_id']:raise ValueError('raw source entity ID required; preserve unknown identity at raw layer')
        stream=canonical({k:body[k] for k in ['source_id','canonical_entity_id','provider_entity_id','event_id','feature_id']})
        semantic={k:v for k,v in body.items() if k not in ['first_observed_time','acquisition_time','raw_payload_hash','source_url','publication_time','revision_time','publication_evidence']}
        digest=hashlib.sha256(canonical(semantic).encode()).hexdigest()
        with sqlite3.connect(self.path,timeout=30) as db:
            db.execute('BEGIN IMMEDIATE');old=db.execute('SELECT body,semantic_hash FROM observations WHERE stream_key=? ORDER BY seq DESC LIMIT1'.replace('LIMIT1','LIMIT 1'),(stream,)).fetchone()
            if old and old[1]==digest:return json.loads(old[0]),False
            previous=json.loads(old[0]) if old else None
            # A replay must not insert a transition whose observation clock travels backward.
            from .contracts import utc
            if previous and utc(body['first_observed_time'])==utc(previous['first_observed_time']):raise ValueError('conflicting values at same observation clock')
            if previous and utc(body['first_observed_time'])<utc(previous['first_observed_time']):raise ValueError('out-of-order observation must remain separate evidence')
            body.update(previous_observed_value=previous['feature_value'] if previous else None,previous_observation_id=previous['observation_id'] if previous else None)
            oid=hashlib.sha256(canonical(body).encode()).hexdigest();body['observation_id']=oid
            db.execute('INSERT INTO observations(observation_id,stream_key,semantic_hash,body) VALUES(?,?,?,?)',(oid,stream,digest,canonical(body)))
            return body,True
    def read(self):
        with sqlite3.connect(self.path) as db:return [json.loads(r[0]) for r in db.execute('SELECT body FROM observations ORDER BY seq')]

def write_dataset(frame,path,metadata):
    """Version paths must be new. No hidden index or wall-clock data in payload."""
    path=Path(path);manifest=path.with_suffix(path.suffix+'.manifest.json')
    if path.exists() or manifest.exists():raise FileExistsError('dataset version already exists')
    path.parent.mkdir(parents=True,exist_ok=True)
    # Canonical ordering supplied by the caller; persisted column order is explicit.
    frame.to_parquet(path,index=False)
    raw=path.read_bytes();out=dict(metadata,path=str(path),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),rows=len(frame),columns=list(frame.columns))
    with manifest.open('x') as f:f.write(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
    return out

class IncrementalFeatures:
    """Only changed source/transform partitions rebuild; published bytes never mutate."""
    def __init__(self,root):self.root=Path(root)
    def build(self,partition,source_hashes,transformation_hash,construct):
        hashes=list(source_hashes)
        if not hashes or any(len(x)!=64 or any(c not in '0123456789abcdef' for c in x) for x in hashes+[transformation_hash]):raise ValueError('exact source and transformation SHA256s required')
        config={'partition':partition,'source_hashes':sorted(hashes),'transformation_hash':transformation_hash};key=hashlib.sha256(canonical(config).encode()).hexdigest();prefix=hashlib.sha256(partition.encode()).hexdigest()[:16];path=self.root/prefix/key/'features.parquet';manifest=path.with_suffix('.parquet.manifest.json')
        if manifest.exists():
            saved=json.loads(manifest.read_text())
            if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest()!=saved['sha256']:raise ValueError('published feature partition corrupt')
            return dict(saved,cache_hit=True)
        return dict(write_dataset(construct(),path,config),cache_hit=False)
