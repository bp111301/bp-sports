"""Bounded, default-deny collection coordinator; no scheduler or prediction writer.

Every HTTP request reserves quota and checkpoints BEFORE transport. A crash may
waste reserved quota, but cannot legitimately refund uncertain network use. The
caller supplies reviewed policy/storage and trusted adapters; JSON cannot import
arbitrary code. Nothing in this module activates a workflow or candidate.
"""
from __future__ import annotations
from contextlib import contextmanager
from datetime import datetime,timedelta,timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
import argparse,fcntl,hashlib,json,os,random,re,sqlite3,time,signal,threading
import requests
from research.phase2b_20261216.core.acquisition import Fetcher,AccessBlocked,RateLimited,FetchError
from research.phase2d_20261217.observations import ObservationArchive

SCHEMA='phase2e-coordinator-v1'
class Blocked(RuntimeError):pass
class LimitReached(Blocked):pass
class Deferred(Blocked):
 def __init__(self,reason,until,http_status=None):self.until=until;self.http_status=http_status;super().__init__(reason)

def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
def instant(s):
 t=s if isinstance(s,datetime) else datetime.fromisoformat(s.replace('Z','+00:00'))
 if t.utcoffset() is None:raise ValueError('aware clock required')
 return t.astimezone(timezone.utc)
def utcnow():return datetime.now(timezone.utc)
def hashvalue(value):return hashlib.sha256(canonical(value).encode()).hexdigest()

def retry_at(value,now):
 try:
  delay=max(0,float(value));return now+timedelta(seconds=min(delay,86400))
 except (ValueError,TypeError):
  try:return max(now,parsedate_to_datetime(str(value)).astimezone(timezone.utc))
  except Exception:return now+timedelta(minutes=5)

@contextmanager
def wall_timeout(seconds):
 if threading.current_thread() is not threading.main_thread():raise Blocked('hard deadline requires the collector main thread')
 if signal.getitimer(signal.ITIMER_REAL)[0]>0:raise Blocked('existing process alarm; use isolated collector process')
 previous=signal.getsignal(signal.SIGALRM)
 def expired(signum,frame):raise LimitReached('hard execution deadline reached; evidence and quota retained')
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,seconds)
 try:yield
 finally:signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,previous)

def nflverse_metadata_records(payload):
 from research.phase2e_20261217.policy.metadata import normalize_release_metadata
 parsed=normalize_release_metadata(json.loads(payload));out=[]
 for row in parsed['records']:
  out.append({'canonical_entity_id':'NFL:nflverse:release:'+row['provider_entity_id'],'provider_entity_id':row['provider_entity_id'],'event_id':None,'feature_id':row['feature_id'],'feature_value':row['value'],'event_time':None,'effective_time':None,'publication_time':None,'revision_time':None,'source_version':'nflverse-release-metadata-v1','data_quality_status':'limited','identity_validation_status':'verified','missingness_reason':row['missingness_reason'],'transformation_version':'phase2e-nflverse-metadata-v1','evidence_class':'verified_point_in_time','publication_evidence':None,'reconstruction_basis':None,'data_kind':'announcement','sport':'NFL'})
 return out

def nflverse_repository_metadata_records(payload):
 from research.phase2e_20261217.policy.metadata import normalize_repository_metadata
 parsed=normalize_repository_metadata(json.loads(payload));out=[]
 for row in parsed['records']:
  out.append({'canonical_entity_id':'NFL:github:nflverse-repository:'+row['provider_entity_id'],'provider_entity_id':row['provider_entity_id'],'event_id':None,'feature_id':row['feature_id'],'feature_value':row['value'],'event_time':None,'effective_time':None,'publication_time':None,'revision_time':None,'source_version':'nflverse-repository-metadata-v1','data_quality_status':'limited','identity_validation_status':'verified','missingness_reason':row['missingness_reason'],'transformation_version':'phase2e-nflverse-repository-metadata-v1','evidence_class':'verified_point_in_time','publication_evidence':None,'reconstruction_basis':None,'data_kind':'announcement','sport':'NFL'})
 return out

class Ledger:
 def __init__(self,path):
  self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
  if self.path.exists() and self.path.stat().st_size:
   try:
    with sqlite3.connect(f'file:{self.path.as_posix()}?mode=ro',uri=True) as probe:version=probe.execute('SELECT version FROM metadata').fetchone()[0]
   except Exception as exc:raise Blocked('foreign runner database; no mutation') from exc
   if version!=SCHEMA:raise Blocked('runner schema mismatch; no silent reset')
  with self.connect() as c:
   present=c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
   if present:
    try:version=c.execute('SELECT version FROM metadata').fetchone()[0]
    except Exception as e:raise Blocked('foreign runner database') from e
    if version!=SCHEMA:raise Blocked('runner schema mismatch; no silent reset')
   c.executescript('''CREATE TABLE IF NOT EXISTS metadata(version TEXT PRIMARY KEY);
   CREATE TABLE IF NOT EXISTS runs(run_id TEXT PRIMARY KEY,collector_id TEXT NOT NULL,status TEXT NOT NULL,started_at TEXT NOT NULL,finished_at TEXT,requests INTEGER NOT NULL DEFAULT0,charged_bytes INTEGER NOT NULL DEFAULT0,received_bytes INTEGER NOT NULL DEFAULT0,result TEXT);
   CREATE TABLE IF NOT EXISTS daily(day TEXT NOT NULL,bucket TEXT NOT NULL,requests INTEGER NOT NULL,charged_bytes INTEGER NOT NULL,PRIMARY KEY(day,bucket));
   CREATE TABLE IF NOT EXISTS reservations(id TEXT PRIMARY KEY,run_id TEXT NOT NULL,day TEXT NOT NULL,source_id TEXT NOT NULL,reserved INTEGER NOT NULL,charged INTEGER NOT NULL,received INTEGER NOT NULL DEFAULT0,finished INTEGER NOT NULL DEFAULT0);
   CREATE TABLE IF NOT EXISTS cooldown(source_id TEXT PRIMARY KEY,until_at TEXT NOT NULL,reason TEXT NOT NULL);
   CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY,body TEXT NOT NULL);'''.replace('DEFAULT0','DEFAULT 0'))
   c.execute('INSERT OR IGNORE INTO metadata VALUES(?)',(SCHEMA,))
 def connect(self):
  c=sqlite3.connect(self.path,timeout=10);c.execute('PRAGMA busy_timeout=10000');c.execute('PRAGMA journal_mode=WAL');c.execute('PRAGMA synchronous=FULL');return c
 def start(self,run_id,collector_id,at):
  with self.connect() as c:
   c.execute('BEGIN IMMEDIATE')
   old=c.execute('SELECT status,result FROM runs WHERE run_id=?',(run_id,)).fetchone()
   if old:return False
   c.execute('INSERT INTO runs(run_id,collector_id,status,started_at) VALUES(?,?,?,?)',(run_id,collector_id,'running',at));return True
 def event(self,body):
  with self.connect() as c:c.execute('INSERT INTO events(body) VALUES(?)',(canonical(body),))
 def reserve(self,run_id,source_id,at,max_response,caps,source_day_cap):
  day=instant(at).date().isoformat()
  with self.connect() as c:
   c.execute('BEGIN IMMEDIATE');row=c.execute('SELECT requests,charged_bytes FROM runs WHERE run_id=?',(run_id,)).fetchone()
   if row[0]>=caps['max_requests_run'] or row[1]+max_response>caps['max_bytes_run']:raise LimitReached('per-run request/byte ceiling')
   for bucket,reqcap in [('*',caps.get('max_requests_day_global',caps['max_requests_day'])),('source:'+source_id,min(caps['max_requests_day'],source_day_cap))]:
    r=c.execute('SELECT requests,charged_bytes FROM daily WHERE day=? AND bucket=?',(day,bucket)).fetchone() or (0,0)
    if r[0]>=reqcap or r[1]+max_response>caps['max_bytes_day']:raise LimitReached('persistent daily request/byte ceiling')
   rid=hashvalue({'run_id':run_id,'request_number':row[0]+1,'source_id':source_id,'at':at})
   c.execute('INSERT INTO reservations(id,run_id,day,source_id,reserved,charged) VALUES(?,?,?,?,?,?)',(rid,run_id,day,source_id,max_response,max_response))
   c.execute('UPDATE runs SET requests=requests+1,charged_bytes=charged_bytes+? WHERE run_id=?',(max_response,run_id))
   for bucket in ['*','source:'+source_id]:c.execute('INSERT INTO daily VALUES(?,?,1,?) ON CONFLICT(day,bucket) DO UPDATE SET requests=requests+1,charged_bytes=charged_bytes+excluded.charged_bytes',(day,bucket,max_response))
   return rid
 def settle(self,rid,received,complete):
  with self.connect() as c:
   c.execute('BEGIN IMMEDIATE');r=c.execute('SELECT run_id,day,source_id,reserved,finished FROM reservations WHERE id=?',(rid,)).fetchone()
   if not r or r[4]:return
   charged=received if complete else r[3];refund=r[3]-charged
   c.execute('UPDATE reservations SET charged=?,received=?,finished=1 WHERE id=?',(charged,received,rid));c.execute('UPDATE runs SET charged_bytes=charged_bytes-?,received_bytes=received_bytes+? WHERE run_id=?',(refund,received,r[0]))
   for bucket in ['*','source:'+r[2]]:c.execute('UPDATE daily SET charged_bytes=charged_bytes-? WHERE day=? AND bucket=?',(refund,r[1],bucket))
 def defer(self,source_id,until,reason):
  with self.connect() as c:c.execute('INSERT INTO cooldown VALUES(?,?,?) ON CONFLICT(source_id) DO UPDATE SET until_at=MAX(cooldown.until_at,excluded.until_at),reason=CASE WHEN cooldown.until_at>=excluded.until_at THEN cooldown.reason ELSE excluded.reason END',(source_id,until,reason))
 def cooldown(self,source_id):
  with self.connect() as c:return c.execute('SELECT until_at,reason FROM cooldown WHERE source_id=?',(source_id,)).fetchone()
 def finish(self,run_id,result,at):
  with self.connect() as c:c.execute('UPDATE runs SET status=?,finished_at=?,result=? WHERE run_id=?',(result['status'],at,canonical(result),run_id))
 def summary(self,run_id):
  with self.connect() as c:
   r=c.execute('SELECT status,requests,charged_bytes,received_bytes FROM runs WHERE run_id=?',(run_id,)).fetchone()
   return dict(zip(['status','requests','charged_response_body_bytes','received_response_body_bytes'],r))
 def recover_interrupted(self,run_id,at):
  with self.connect() as c:
   c.execute('BEGIN IMMEDIATE');r=c.execute('SELECT status FROM runs WHERE run_id=?',(run_id,)).fetchone()
   if not r or r[0]!='running':return False
   c.execute('UPDATE runs SET status=?,finished_at=? WHERE run_id=?',('interrupted_quota_retained',at,run_id));return True

class BudgetResponse:
 def __init__(self,response,session,rid):self.response=response;self.session=session;self.rid=rid;self.received=0;self.complete=response.status_code==304;self.closed=False
 def __getattr__(self,name):return getattr(self.response,name)
 def iter_content(self,*args,**kw):
  # urllib3.read(amt) bounds application body consumption even when the server
  # omits or lies about Content-Length. Do not ask for a byte beyond the cap.
  if hasattr(self.response,'raw') and callable(getattr(self.response.raw,'read',None)):
   while True:
    self.session.check_deadline();remaining=self.session.max_response-self.received
    if remaining<=0:
     declared=self.response.headers.get('Content-Length')
     if declared is not None and str(declared).isdigit() and int(declared)==self.received:self.complete=True;return
     raise LimitReached('unknown-length body reached hard ceiling')
    amount=min(65536,remaining);chunk=self.response.raw.read(amount)
    self.session.check_deadline()
    if not chunk:self.complete=True;return
    self.received+=len(chunk)
    if self.received>self.session.max_response:raise LimitReached('transport violated requested body bound')
    yield chunk
    if len(chunk)<amount:self.complete=True;return
  else:
   # Fixture transports only: production injection is disallowed.
   for chunk in self.response.iter_content(*args,**kw):
    self.session.check_deadline();self.received+=len(chunk)
    if self.received>self.session.max_response:raise LimitReached('response exceeded reserved body budget')
    yield chunk
   self.complete=True

 def close(self):
  if self.closed:return
  self.closed=True
  try:self.response.close()
  finally:self.session.ledger.settle(self.rid,self.received,self.complete)

class BudgetSession:
 def __init__(self,coordinator,run_id,config,caps,mode,policy,deadline,transport):
  self.owner=coordinator;self.ledger=coordinator.ledger;self.run_id=run_id;self.config=config;self.caps=caps;self.mode=mode;self.policy=policy;self.deadline=deadline;self.transport=transport;self.max_response=caps['max_response_bytes'];self.last=None;self.last_status=None
 def check_deadline(self):
  if self.owner.monotonic()>=self.deadline:raise LimitReached('maximum run execution time')
 def get(self,url,**kw):
  self.check_deadline();cfg=dict(self.config,url=url);gate=self.owner.policy_gate(cfg,mode=self.mode)
  if not gate.get('allowed'):raise AccessBlocked('redirect/request endpoint denied by reviewed source policy')
  interval=max(float(gate.get('min_interval_seconds') or 0),float(self.config.get('min_interval_seconds',0)))
  cooldown=self.ledger.cooldown(self.config['source_id'])
  if cooldown and instant(cooldown[0])>self.owner.now():raise Deferred(cooldown[1],cooldown[0],429 if cooldown[1].startswith('HTTP429') else None)
  at=self.owner.now();rid=self.ledger.reserve(self.run_id,self.config['source_id'],at.isoformat(),self.max_response,self.caps,int(gate.get('max_requests_day') or self.caps['max_requests_day']))
  # Reservation survives remote restart BEFORE any possible network use.
  if interval:self.ledger.defer(self.config['source_id'],(at+timedelta(seconds=interval)).isoformat(),'minimum_source_interval')
  self.owner.checkpoint_required(self.mode)
  self.check_deadline()
  remaining=max(.001,self.deadline-self.owner.monotonic());kw['timeout']=min(float(kw.get('timeout',15)),remaining);kw['allow_redirects']=False
  try:r=self.transport.get(url,**kw);self.last_status=r.status_code
  except BaseException:
   self.ledger.settle(rid,0,False);raise
  return BudgetResponse(r,self,rid)

class Coordinator:
 def __init__(self,root,*,policy_gate,storage_gate,checkpoint=None,health=None,approved_root=Path('/workspace/bp-phase2e-data'),fixture=False,clock=None,monotonic=None,sleep=None,transport=None):
  if not fixture and any(v is not None for v in [clock,monotonic,sleep,transport]):raise ValueError('clock/transport injection is fixture-only')
  self.root=Path(root).resolve();approved=Path(approved_root).resolve();repo=Path(__file__).resolve().parents[2]
  if approved not in self.root.parents or repo==self.root or repo in self.root.parents:raise ValueError('isolated private control root required')
  self.root.mkdir(mode=0o700,parents=True,exist_ok=True);os.chmod(self.root,0o700)
  self.policy_gate=policy_gate;self.storage_gate=storage_gate;self.checkpoint=checkpoint;self.health=health;self.fixture=fixture;self.now=clock or utcnow;self.monotonic=monotonic or time.monotonic;self.sleep=sleep or time.sleep;self.transport=transport or requests.Session()
  with (self.root/'.init.lock').open('a+b') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);self.ledger=Ledger(self.root/'control.sqlite')
 def checkpoint_required(self,mode):
  if self.checkpoint is None:
   if mode=='automated':raise Blocked('durable checkpoint callback required before transport')
   return
  result=self.checkpoint(self.root)
  if not result or not result.get('verified'):raise Blocked('durable checkpoint verification failed')
 def _health(self,cfg,run_id,status,result):
  if self.health is None:return
  outcome={'success':'success','delayed':'delayed','disabled':'disabled','under_review':'under_review','blocked':'blocked'}.get(status,'failure')
  res=result.get('resource',{});storage=result.get('storage',{})
  health_storage={k:storage[k] for k in ['private','durable','restore_verified'] if k in storage}
  self.health.record_attempt(cfg['collector_id'],run_id,outcome,reason=result.get('reason'),http_status=result.get('http_status'),records_seen=result.get('normalized_records',0),new_observations=result.get('changed_observations',0),resource={'requests':res.get('requests',0),'response_body_bytes':res.get('received_response_body_bytes',0),'elapsed_seconds':res.get('elapsed_seconds',0)},storage=health_storage,schema_changed=bool(result.get('schema_changed')),identity_conflict=bool(result.get('identity_conflict')),missing_count=int(result.get('missing_count',0)))

 def run(self,config,*,run_id,adapter,mode='automated'):
  if self.fixture:return self._run(config,run_id=run_id,adapter=adapter,mode=mode)
  seconds=config.get('max_seconds')
  if isinstance(seconds,bool) or not isinstance(seconds,(int,float)) or not 0<seconds<=300:raise Blocked('explicit hard execution ceiling <=300seconds required')
  with wall_timeout(seconds):return self._run(config,run_id=run_id,adapter=adapter,mode=mode)
 def _run(self,config,*,run_id,adapter,mode='automated'):
  if mode not in ['automated','bounded_manual']:raise ValueError('unsupported collection mode')
  if not re.fullmatch(r'[A-Za-z0-9_.:-]{1,150}',run_id):raise ValueError('explicit logical run ID required')
  cfg=dict(config)
  for k in ['collector_id','source_id','url']:
   if not isinstance(cfg.get(k),str) or not cfg[k]:raise ValueError('missing collector contract '+k)
  start=self.monotonic();storage={};result={};session=None;stage='gating'
  with (self.root/'.run.lock').open('a+b') as lock:
   try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
   except BlockingIOError:return {'status':'duplicate_or_concurrent_skipped','network_requests':0,'activation_claimed':False}
   if not self.ledger.start(run_id,cfg['collector_id'],self.now().isoformat()):return {'status':'duplicate_run_skipped','network_requests':0,'activation_claimed':False}
   try:
    if not cfg.get('enabled',False):raise Blocked('collector explicitly disabled')
    gate=self.policy_gate(cfg,mode=mode)
    if not gate.get('allowed'):raise Blocked('source policy: '+str(gate.get('reason','not approved')))
    if gate.get('retain_raw_allowed',gate.get('raw_retention_allowed')) is not True:raise Blocked('source policy does not approve private raw retention')
    raw_storage=dict(self.storage_gate());storage={k:raw_storage[k] for k in ['ready','private','durable','restore_verified','free_or_cost_capped','unattended_access_verified','reason','remote_private_verified','remote_restore_verified','runtime_state_restored'] if k in raw_storage}
    requirements=['private','restore_verified','free_or_cost_capped']+(['ready','durable','unattended_access_verified'] if mode=='automated' else [])
    if any(storage.get(k) is not True for k in requirements):raise Blocked('storage gate: '+str(storage.get('reason','requirements incomplete')))
    if mode=='automated' and not self.fixture and storage.get('runtime_state_restored') is not True:raise Blocked('current runner control/archive state has not been restored and verified; refuse ephemeral reset')
    if mode=='bounded_manual' and not storage.get('durable') and not cfg.get('allow_local_manual_pilot',False):raise Blocked('local-only manual pilot must be explicit')
    caps={k:int(cfg[k]) for k in ['max_requests_run','max_requests_day','max_bytes_run','max_bytes_day','max_response_bytes','max_storage_bytes']};caps['max_seconds']=float(cfg['max_seconds'])
    requested_global=cfg.get('max_requests_day_global',cfg.get('shared_max_requests_day',caps['max_requests_day']))
    if 'max_requests_day_global' in cfg or 'shared_max_requests_day' in cfg:
     shared=gate.get('shared_request_budget_key');limit=gate.get('shared_max_requests_day')
     if not shared or cfg.get('shared_request_budget_key')!=shared or isinstance(limit,bool) or not isinstance(limit,int) or isinstance(requested_global,bool) or not isinstance(requested_global,int) or not 1<=requested_global<=limit:raise Blocked('shared global request budget lacks matching reviewed scope/cap')
     declared_shared=cfg.get('shared_max_requests_day',requested_global)
     if isinstance(declared_shared,bool) or not isinstance(declared_shared,int) or not requested_global<=declared_shared<=limit:raise Blocked('shared global request cap exceeds approved declaration')
    caps['max_requests_day_global']=requested_global
    if any(v<=0 for v in caps.values()) or caps['max_seconds']>300 or caps['max_requests_run']>50 or caps['max_response_bytes']>5_000_000:raise Blocked('invalid or excessive configured resource ceilings')
    max_records=int(cfg.get('max_normalized_records',100));max_normalized_bytes=int(cfg.get('max_normalized_bytes',500000))
    if not 1<=max_records<=5000 or not 1<=max_normalized_bytes<=5000000:raise Blocked('normalized output ceiling invalid')
    used=sum(p.stat().st_size for p in self.root.rglob('*') if p.is_file())
    projected=2*caps['max_bytes_run']+2*max_normalized_bytes+8192*max_records+262144
    if used+projected>caps['max_storage_bytes']:raise LimitReached('projected private storage ceiling')
    deadline=start+caps['max_seconds'];session=BudgetSession(self,run_id,cfg,caps,mode,gate,deadline,self.transport);fetcher=Fetcher(self.root/'http',session=session,sleep=self.sleep,clock=self.monotonic)
    stage='fetch';attempts=0;max_retry=min(max(int(cfg.get('max_retries',1)),0),2);receipt=None
    while True:
     try:
      receipt=fetcher.fetch(cfg['url'],cfg['source_id'],access_allowed=True,refresh=True,min_interval=0,max_bytes=caps['max_response_bytes'],timeout=min(15,caps['max_seconds']),allowed_redirect_hosts=tuple(cfg.get('allowed_redirect_hosts',[])));break
     except RateLimited as exc:
      until=retry_at(exc.retry_after,self.now()).isoformat();self.ledger.defer(cfg['source_id'],until,'HTTP429_retry_after');raise Deferred('rate limited; defer without immediate retry',until,429)
     except FetchError as exc:
      if isinstance(exc,AccessBlocked):raise
      if 'byte budget' in str(exc) or 'declared byte budget' in str(exc):raise LimitReached(str(exc))
      if not ('HTTP5' in str(exc) or 'interrupted' in str(exc)) or attempts>=max_retry:raise
      delay=min(2**attempts+(.1 if self.fixture else random.uniform(0,.5)),4.5);attempts+=1
      if self.monotonic()+delay>=deadline:raise Deferred('bounded backoff exceeds remaining execution budget',(self.now()+timedelta(seconds=delay)).isoformat())
      self.sleep(delay)
    session.check_deadline();payload=Path(receipt['path']).read_bytes();stage='normalization';records=adapter(payload)
    if not isinstance(records,list):raise ValueError('adapter schema must return normalized list')
    session.check_deadline()
    if len(records)>max_records or len(canonical(records).encode())>max_normalized_bytes:raise LimitReached('normalized output exceeds row/byte ceiling')
    used=sum(p.stat().st_size for p in self.root.rglob('*') if p.is_file())
    if used+len(payload)+2*len(canonical(records).encode())+8192*len(records)+262144>caps['max_storage_bytes']:raise LimitReached('pre-persistence projected storage ceiling')
    stage='persistence';poll_status=304 if receipt.get('not_modified') else receipt['http_status']
    archive=ObservationArchive(self.root/'archive',approved_root=self.root.parent);saved=archive.record_poll(payload,records,source_id=cfg['source_id'],source_url=receipt['source_url'],http_status=poll_status,etag=receipt.get('etag'),http_last_modified=receipt.get('http_last_modified'),source_schema_version=cfg.get('source_schema_version','unknown'))
    if sum(p.stat().st_size for p in self.root.rglob('*') if p.is_file())>caps['max_storage_bytes']:raise LimitReached('post-write storage ceiling; acquired evidence retained, future collection blocked')
    # Do not report success until resulting observations and quota are durable.
    stage='checkpoint';self.checkpoint_required(mode)
    result={'source_policy_status':gate.get('status'),'attribution':gate.get('attribution'),'collector_contract_sha256':hashvalue(cfg),'status':'success','http_status':poll_status,'validated_cache_confirmation':bool(receipt.get('not_modified')),'normalized_records':len(records),'changed_observations':saved['changed_count'],'payload_sha256':receipt['sha256'],'poll_receipt':saved['receipt'],'retry_attempts':attempts}
   except Deferred as exc:result={'status':'delayed','reason':str(exc),'next_allowed_at':exc.until,'http_status':exc.http_status}
   except (Blocked,AccessBlocked) as exc:result={'status':'disabled' if not cfg.get('enabled') else 'blocked','reason':str(exc),'http_status':session.last_status if session else None,'failure_stage':stage}
   except Exception as exc:result={'status':'temporarily_unavailable','reason':type(exc).__name__+': '+str(exc),'http_status':session.last_status if session else None,'failure_stage':stage,'schema_changed':stage=='normalization' and isinstance(exc,(ValueError,TypeError)),'identity_conflict':stage=='normalization' and 'identity' in str(exc).lower()}
   result.update(run_id=run_id,collector_id=cfg['collector_id'],mode=mode,activation_claimed=False,storage=storage,resource={k:v for k,v in self.ledger.summary(run_id).items() if k!='status'});result['resource']['elapsed_seconds']=max(0,self.monotonic()-start)
   self.ledger.event(dict(result,recorded_at=self.now().isoformat()));self.ledger.finish(run_id,result,self.now().isoformat())
   # Seal final run state before reporting a healthy attempt. Health is a derived
   # index; its conservative restart replay can use this durable run event.
   if self.checkpoint and self.monotonic()<start+float(cfg.get('max_seconds',0)):
    try:self.checkpoint_required(mode);result['final_run_checkpoint_verified']=True
    except Exception as exc:
     result['final_run_checkpoint_verified']=False;result['final_checkpoint_warning']=str(exc)
     if result['status']=='success':result.update(status='degraded_storage',reason='data checkpoint passed, final run-state checkpoint failed')
     self.ledger.event(dict(result,recorded_at=self.now().isoformat()));self.ledger.finish(run_id,result,self.now().isoformat())
   elif mode=='automated' and result['status']=='success':
    result.update(status='degraded_storage',reason='deadline prevented final run-state checkpoint',final_run_checkpoint_verified=False)
    self.ledger.event(dict(result,recorded_at=self.now().isoformat()));self.ledger.finish(run_id,result,self.now().isoformat())
   try:self._health(cfg,run_id,result['status'],result)
   except Exception as exc:
    result['health_recording_error']=type(exc).__name__+': '+str(exc)
    if result['status']=='success':result.update(status='degraded_health',reason='data durable but health index write failed')
    self.ledger.event(dict(result,recorded_at=self.now().isoformat()));self.ledger.finish(run_id,result,self.now().isoformat())
   return result

 def recover_interrupted(self,run_id):
  with (self.root/'.run.lock').open('a+b') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
   return self.ledger.recover_interrupted(run_id,self.now().isoformat())

def main():
 p=argparse.ArgumentParser(description='Default-deny collector plan validator; no scheduler/model/remote activation.')
 p.add_argument('--config',type=Path,required=True);p.add_argument('--dry-run',action='store_true',required=True)
 a=p.parse_args();cfg=json.loads(a.config.read_text())
 print(json.dumps({'mode':'dry_run_only','collector_id':cfg.get('collector_id'),'configured_enabled':bool(cfg.get('enabled',False)),'activation':False,'network_requests':0,'requirements':['reviewed source gate','private restore-tested storage','verified unattended access','persistent per-request checkpoint','explicit scoped resource ceilings'],'note':'The Python Coordinator API runs trusted adapters only after every gate; this CLI does not activate collection.'},indent=2))
if __name__=='__main__':main()
