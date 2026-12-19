"""Persistent research collector health; no scheduler, network or notification sender.

Attempt receipts append. Incident transitions deduplicate semantic state/reason;
clock-only polling and unchanged counters never create new incident events.
"""
from __future__ import annotations
from datetime import datetime,timezone
from pathlib import Path
from contextlib import contextmanager
import argparse,hashlib,json,math,re,sqlite3,uuid,fcntl
from urllib.parse import urlparse,parse_qs

SCHEMA='phase2e-collection-health-v2'
STATES={'healthy','delayed','stale','temporarily_unavailable','blocked','disabled','under_review'}
OUTCOMES={'success','failure','blocked','disabled','under_review','delayed'}
INCIDENT_STATES={'delayed','stale','temporarily_unavailable','blocked'}

def utc(value):
 t=value if isinstance(value,datetime) else datetime.fromisoformat(str(value).replace('Z','+00:00'))
 if t.utcoffset() is None:raise ValueError('aware timestamp required')
 return t.astimezone(timezone.utc)
def iso(value):return utc(value).isoformat()
def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(value):return hashlib.sha256(canonical(value).encode()).hexdigest()
def stable_reason(reason):
 s=str(reason or '')[:500]
 s=re.sub(r'\d{4}-\d\d-\d\dT[0-9:.+Z-]+','<clock>',s)
 s=re.sub(r'\b\d+(?:\.\d+)?\s*(seconds?|secs?|minutes?|mins?|hours?)\b','<duration>',s,flags=re.I)
 return s

def _safe(value):
 if isinstance(value,dict):
  if any(re.search(r'(?:token|password|secret|credential|authorization|access_key)',str(k),re.I) for k in value):raise ValueError('health data must not contain credentials')
  for v in value.values():_safe(v)
 elif isinstance(value,list):
  for v in value:_safe(v)
 canonical(value)

def collector_health(config,attempts,as_of):
 cut=utc(as_of);rows=sorted([a for a in attempts if utc(a['at'])<=cut and utc(a.get('received_at',a['at']))<=cut],key=lambda r:(utc(r['at']),r['attempt_id']))
 last=rows[-1] if rows else None;success=[r for r in rows if r['outcome']=='success'];good=success[-1] if success else None
 failures=0
 for row in reversed(rows):
  if row['outcome']=='success':break
  if row['outcome']=='failure':failures+=1
 consecutive_unsuccessful=0
 for row in reversed(rows):
  if row['outcome']=='success':break
  if row['outcome'] in {'failure','delayed'}:consecutive_unsuccessful+=1
 age=(cut-utc(good['at'])).total_seconds() if good else None
 outcome=last['outcome'] if last else None
 if outcome in {'disabled','under_review'}:state=outcome;reason=(last or {}).get('reason') or outcome
 elif config.get('review_status')=='blocked':state='blocked';reason='source_or_activation_blocked'
 elif config.get('review_status')!='approved':state='under_review';reason='source_or_activation_under_review'
 elif not config.get('enabled',False):state='disabled';reason='collector_disabled'
 elif last and (last.get('schema_changed') or last.get('identity_conflict')):state='blocked';reason='schema_change' if last.get('schema_changed') else 'identity_conflict'
 elif outcome=='blocked':state='blocked';reason=last.get('reason') or 'activation_gate_failed'
 elif age is not None and age>config['stale_after_seconds']:state='stale';reason='successful_collection_stale'
 elif outcome=='delayed' or last and last.get('http_status')==429:state='delayed';reason=last.get('reason') or 'rate_limited_or_resource_deferred'
 elif outcome=='failure':state='temporarily_unavailable';reason=last.get('reason') or 'source_failure'
 elif good is None:state='delayed';reason='no_successful_collection_yet'
 elif age>config['fresh_after_seconds']:state='delayed';reason='successful_collection_overdue'
 elif last and last.get('missing_count',0)>0:state='delayed';reason='missing_required_data'
 else:state='healthy';reason='successful_collection_fresh'
 seen=sum(a.get('records_seen',0) for a in rows);new=sum(a.get('new_observations',0) for a in rows)
 resource={};resource_reporting_attempts={}
 for k in ['requests','response_body_bytes','elapsed_seconds']:
  values=[a.get('resource',{}).get(k) for a in rows if a.get('resource',{}).get(k) is not None]
  resource[k]=sum(float(v) for v in values) if values else None
  resource_reporting_attempts[k]=len(values)
 expected=last.get('coverage_expected') if last else None;observed=last.get('coverage_observed') if last else None
 return {'collector_id':config['collector_id'],'sport':config.get('sport'),'state':state,'reason':stable_reason(reason),'enabled':config.get('enabled',False),'automatically_running':bool(config.get('activated',False)),'activation_reference':config.get('activation_reference'),'review_status':config.get('review_status'),'last_attempt_at':last['at'] if last else None,'last_success_at':good['at'] if good else None,'seconds_since_success':age,'source_availability':{'success':'available','failure':'temporarily_unavailable','blocked':'blocked','disabled':'disabled','under_review':'under_review','delayed':'delayed'}.get(outcome,'unknown'),'last_http_status':last.get('http_status') if last else None,'last_attempt_reason':last.get('reason') if last else None,'consecutive_failures':failures,'consecutive_unsuccessful_attempts':consecutive_unsuccessful,'attempts':len(rows),'schema_change_attempts':sum(bool(a.get('schema_changed')) for a in rows),'identity_conflict_attempts':sum(bool(a.get('identity_conflict')) for a in rows),'missing_data_count':sum(a.get('missing_count',0) for a in rows),'normalized_records':seen,'new_semantic_observations':new,'duplicate_observation_rate':(seen-new)/seen if seen else None,'coverage_expected':expected,'coverage_observed':observed,'coverage':observed/expected if expected else None,'resource_consumption':resource,'resource_reporting_attempts':resource_reporting_attempts,'resource_note':'Totals cover only attempts with reported metrics; absent metrics remain null, not zero.','storage':last.get('storage',{}) if last else {},'freshness_note':'Last successful actual attempt, not latest failed poll or semantic first-seen clock.','classification':config.get('classification','unknown')}

def health_report(events,as_of,thresholds=None):
 """Pure reducer for trusted fixture/receipt events; no operational activation inference."""
 configs=thresholds or {};collectors=[]
 for cid in sorted(set(configs)|{e['collector_id'] for e in events}):
  conf={'collector_id':cid,'enabled':False,'activated':False,'review_status':'under_review','fresh_after_seconds':3600,'stale_after_seconds':21600,**configs.get(cid,{})}
  rows=[]
  for e in events:
   if e['collector_id']!=cid:continue
   d=dict(e);d.setdefault('outcome',d.get('status'));d.setdefault('attempt_id',d.get('run_id',digest(d)));d.setdefault('received_at',d['at']);d.setdefault('records_seen',d.get('normalized_records',0));d.setdefault('new_observations',d.get('changed_observations',0));rows.append(d)
  collectors.append(collector_health(conf,rows,as_of))
 return {'schema':SCHEMA,'as_of':iso(as_of),'collectors':collectors,'activated_collectors':sum(c['automatically_running'] for c in collectors),'notification_sending_enabled':False,'prospective_performance_claimed':False}

class HealthStore:
 def __init__(self,path,*,mode='operational',clock=None):
  if mode not in {'fixture','operational','archive_replay'}:raise ValueError('unsupported health mode')
  if clock is not None and mode!='fixture':raise ValueError('clock injection is fixture-only')
  self.path=Path(path).resolve();self.mode=mode;self.clock=clock or (lambda:datetime.now(timezone.utc))
  repo=Path(__file__).resolve().parents[2]
  if repo==self.path or repo in self.path.parents:raise ValueError('health database must be outside repository/public records')
  if mode!='fixture' and not any(p.name=='bp-phase2e-data' for p in self.path.parents):raise ValueError('health operational namespace required')
  if self.path.suffix not in {'.sqlite','.db'}:raise ValueError('SQLite health path required')
  self.path.parent.mkdir(parents=True,exist_ok=True)
  with (self.path.parent/(self.path.name+'.init.lock')).open('a+b') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   if self.path.exists() and self.path.stat().st_size:
    with sqlite3.connect(f'file:{self.path}?mode=ro',uri=True) as c:
     try:record=c.execute('SELECT version,mode FROM metadata WHERE id=1').fetchone()
     except (sqlite3.DatabaseError,TypeError) as exc:raise ValueError('not a health database') from exc
     if record!=(SCHEMA,mode):raise ValueError('health schema/mode mismatch; never mix fixture and operational data')
   with self._connect() as c:
    c.executescript('CREATE TABLE IF NOT EXISTS metadata(id INTEGER PRIMARY KEY CHECK(id=1),version TEXT NOT NULL,mode TEXT NOT NULL); CREATE TABLE IF NOT EXISTS configs(seq INTEGER PRIMARY KEY,collector_id TEXT NOT NULL,body TEXT NOT NULL); CREATE TABLE IF NOT EXISTS attempts(seq INTEGER PRIMARY KEY,collector_id TEXT NOT NULL,attempt_id TEXT NOT NULL,body TEXT NOT NULL,UNIQUE(collector_id,attempt_id)); CREATE TABLE IF NOT EXISTS transitions(seq INTEGER PRIMARY KEY,collector_id TEXT NOT NULL,body TEXT NOT NULL);')
    c.execute('INSERT OR IGNORE INTO metadata VALUES(1,?,?)',(SCHEMA,self.mode))
    for table in ['metadata','configs','attempts','transitions']:
     for op in ['UPDATE','DELETE']:c.execute(f"CREATE TRIGGER IF NOT EXISTS immutable_{table}_{op} BEFORE {op} ON {table} BEGIN SELECT RAISE(ABORT,'health history is append-only'); END")
 def _connect(self):
  c=sqlite3.connect(self.path,timeout=20);c.execute('PRAGMA busy_timeout=20000');c.execute('PRAGMA journal_mode=WAL');return c
 @contextmanager
 def _tx(self):
  c=self._connect()
  try:c.execute('BEGIN IMMEDIATE');yield c;c.commit()
  except BaseException:c.rollback();raise
  finally:c.close()
 def _now(self):return iso(self.clock())
 def configure_collector(self,collector_id,*,enabled=False,review_status='under_review',fresh_after_seconds=3600,stale_after_seconds=21600,activated=False,activation_reference=None,sport=None):
  if not collector_id or review_status not in {'approved','under_review','blocked'}:raise ValueError('collector identity/review status required')
  if not 0<fresh_after_seconds<stale_after_seconds:raise ValueError('ordered positive freshness thresholds required')
  if activated and (not enabled or review_status!='approved' or not activation_reference):raise ValueError('actual activation evidence required')
  conf={'collector_id':collector_id,'enabled':bool(enabled),'review_status':review_status,'fresh_after_seconds':fresh_after_seconds,'stale_after_seconds':stale_after_seconds,'activated':bool(activated),'activation_reference':activation_reference,'sport':sport,'classification':self.mode}
  _safe(conf)
  with self._tx() as c:
   old=c.execute('SELECT body FROM configs WHERE collector_id=? ORDER BY seq DESC LIMIT1'.replace('LIMIT1','LIMIT 1'),(collector_id,)).fetchone()
   if old and {k:v for k,v in json.loads(old[0]).items() if k!='configured_at'}==conf:return json.loads(old[0])
   conf['configured_at']=self._now();c.execute('INSERT INTO configs(collector_id,body) VALUES(?,?)',(collector_id,canonical(conf)));self._transition(c,collector_id,conf['configured_at'])
  return conf
 def _collector(self,c,cid,now):
  conf=c.execute('SELECT body FROM configs WHERE collector_id=? ORDER BY seq DESC LIMIT 1',(cid,)).fetchone()
  if not conf:raise ValueError('configure collector first')
  rows=[json.loads(r[0]) for r in c.execute('SELECT body FROM attempts WHERE collector_id=?',(cid,))]
  return collector_health(json.loads(conf[0]),rows,now)
 def _transition(self,c,cid,now):
  h=self._collector(c,cid,now);semantic={k:h[k] for k in ['state','reason']};semantic['http_status']=h['last_http_status'] if h['state'] in INCIDENT_STATES else None
  old=c.execute('SELECT body FROM transitions WHERE collector_id=? ORDER BY seq DESC LIMIT 1',(cid,)).fetchone();old=json.loads(old[0]) if old else None
  if old and old['semantic']==semantic:return None
  prior=old['semantic']['state'] if old else None
  kind='initialized'
  if h['state'] in INCIDENT_STATES:kind='incident_updated' if prior in INCIDENT_STATES else 'incident_opened'
  elif prior in INCIDENT_STATES:kind='recovered' if h['state']=='healthy' else 'incident_suspended'
  elif old:kind='status_changed'
  event={'transition_id':str(uuid.uuid4()),'collector_id':cid,'at':now,'semantic':semantic,'previous_state':prior,'kind':kind,'external_notification_sent':False}
  c.execute('INSERT INTO transitions(collector_id,body) VALUES(?,?)',(cid,canonical(event)));return event
 def record_attempt(self,collector_id,attempt_id,outcome,*,attempted_at=None,observed_at=None,reason=None,http_status=None,records_seen=0,new_observations=0,coverage_expected=None,coverage_observed=None,resource=None,storage=None,missing_count=0,schema_changed=False,identity_conflict=False,source_id=None,url=None):
  if attempted_at is not None or observed_at is not None:raise ValueError('health attempt clocks are owned by store')
  if outcome not in OUTCOMES or not attempt_id:raise ValueError('known outcome and unique attempt ID required')
  for v in [records_seen,new_observations,missing_count]:
   if isinstance(v,bool) or not isinstance(v,int) or v<0:raise ValueError('nonnegative integer counters required')
  if new_observations>records_seen:raise ValueError('new observations exceed normalized records')
  if coverage_expected is not None and any(isinstance(v,bool) or not isinstance(v,int) for v in [coverage_expected,coverage_observed]):raise ValueError('integer coverage counts required')
  if http_status is not None and (isinstance(http_status,bool) or not isinstance(http_status,int) or not 100<=http_status<=599):raise ValueError('HTTP status required')
  if url is not None:
   parsed=urlparse(url)
   if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password or any(re.search(r'(?:key|token|secret|signature|authorization)',k,re.I) for k in parse_qs(parsed.query)):raise ValueError('non-sensitive HTTPS source URL required')
  if re.search(r'(?:password|token|api_key|apikey|authorization)=',str(reason or ''),re.I):raise ValueError('sensitive reason forbidden')
  if (coverage_expected is None)!=(coverage_observed is None) or coverage_expected is not None and not 0<=coverage_observed<=coverage_expected:raise ValueError('valid paired coverage counts required')
  if outcome=='success' and (http_status is not None and http_status>=400 or (storage or {}).get('write_succeeded') is False):raise ValueError('failed response/storage cannot be a success')
  payload={'collector_id':collector_id,'attempt_id':str(attempt_id),'outcome':outcome,'reason':stable_reason(reason),'http_status':http_status,'records_seen':records_seen,'new_observations':new_observations,'missing_count':missing_count,'coverage_expected':coverage_expected,'coverage_observed':coverage_observed,'resource':resource or {},'storage':storage or {},'schema_changed':bool(schema_changed),'identity_conflict':bool(identity_conflict),'source_id':source_id,'url':url,'classification':self.mode};_safe(payload)
  for k,v in payload['resource'].items():
   if isinstance(v,(float,int)) and (not math.isfinite(v) or v<0):raise ValueError('nonnegative finite resource metrics')
  with self._tx() as c:
   old=c.execute('SELECT body FROM attempts WHERE collector_id=? AND attempt_id=?',(collector_id,str(attempt_id))).fetchone()
   if old:
    body=json.loads(old[0])
    if {k:v for k,v in body.items() if k not in {'at','received_at'}}!=payload:raise ValueError('attempt ID conflict')
    return body
   self._collector(c,collector_id,self._now());now=self._now();latest=c.execute('SELECT body FROM attempts WHERE collector_id=? ORDER BY seq DESC LIMIT 1',(collector_id,)).fetchone()
   if latest and utc(json.loads(latest[0])['at'])>utc(now):raise ValueError('health clock moved backward')
   payload.update(at=now,received_at=now);c.execute('INSERT INTO attempts(collector_id,attempt_id,body) VALUES(?,?,?)',(collector_id,str(attempt_id),canonical(payload)));self._transition(c,collector_id,now)
  return payload
 def check_health(self):
  with self._tx() as c:
   now=self._now();ids=[r[0] for r in c.execute('SELECT DISTINCT collector_id FROM configs')];changed=[x for cid in ids if (x:=self._transition(c,cid,now)) is not None]
  return changed
 def snapshot(self,as_of=None):
  cut=iso(as_of or self._now())
  with sqlite3.connect(f'file:{self.path}?mode=ro',uri=True) as c:
   configs={}
   for row in c.execute('SELECT body FROM configs ORDER BY seq'):
    d=json.loads(row[0])
    if utc(d['configured_at'])<=utc(cut):configs[d['collector_id']]=d
   events=[json.loads(r[0]) for r in c.execute('SELECT body FROM attempts ORDER BY seq')]
   transitions=[json.loads(r[0]) for r in c.execute('SELECT body FROM transitions ORDER BY seq') if utc(json.loads(r[0])['at'])<=utc(cut)]
  
  if any(c.get('classification')!=self.mode for c in configs.values()) or any(e.get('classification')!=self.mode for e in events):raise ValueError('health classification conflict')
  result=health_report([e for e in events if e['collector_id'] in configs],cut,configs);result.update(transitions=transitions,mode=self.mode,writes=False,automatic_monitor_installed=False);return result
 def owner_summary(self,as_of=None):return owner_summary(self.snapshot(as_of))

def owner_summary(report):
 lines=['# Research collection health',f"As of {report['as_of']}. Automatic collectors: {report['activated_collectors']}. No notifications sent.",'','| Collector | State | Last success | Failures | Reason |','|---|---|---|---:|---|']
 for c in report['collectors']:lines.append(f"| {c['collector_id']} | {c['state']} | {c['last_success_at'] or 'never'} | {c['consecutive_failures']} | {c['reason']} |")
 lines.extend(['','Manual/fixture implementation and active scheduling are separate. This summary grants no source/model activation.'])
 return '\n'.join(lines)+'\n'

def main():
 p=argparse.ArgumentParser();p.add_argument('--database',type=Path,required=True);p.add_argument('--as-of');a=p.parse_args()
 # CLI is read-only: do not initialize missing state and call it operational.
 if not a.database.is_file():p.error('existing isolated health database required')
 with sqlite3.connect(f'file:{a.database.resolve()}?mode=ro',uri=True) as c:
  version,mode=c.execute('SELECT version,mode FROM metadata WHERE id=1').fetchone()
 if version!=SCHEMA:p.error('unsupported health schema; choose canonical version')
 store=object.__new__(HealthStore);store.path=a.database.resolve();store.mode=mode;store.clock=lambda:datetime.now(timezone.utc)
 print(store.owner_summary(a.as_of))
if __name__=='__main__':main()
