"""Isolated append-only shadow registry. No production or activation API.

Phase 1 principles are retained: immutable originals, append-only pregame
revisions, identity matching, explicit blocks and final-only corrections. This
research database is separate from every public prediction/accuracy ledger.
"""
from __future__ import annotations
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import hashlib,json,math,sqlite3,uuid,fcntl

SCHEMA='phase2d-shadow-registry-v1'
SPORTS={'NHL','NBA','NFL','CFB','CBB'}
TABLES=('cohorts','schedules','eligible_games','predictions','blocks','grades')
class RegistryError(ValueError):pass
class Conflict(RegistryError):pass

def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(v):return hashlib.sha256(canonical(v).encode()).hexdigest()
def instant(value):
    if isinstance(value,datetime):t=value
    elif isinstance(value,str):t=datetime.fromisoformat(value.replace('Z','+00:00'))
    else:raise RegistryError('aware timestamp required')
    if t.utcoffset() is None:raise RegistryError('aware timestamp required')
    return t.astimezone(timezone.utc)
def clockstr(value):return instant(value).isoformat()
def identity(value):
    if not isinstance(value,str) or not value.strip() or value in {'unknown','None','null'}:raise RegistryError('verified nonempty identity required')
    return value

def hashvalue(value):
    if not isinstance(value,str) or len(value)!=64 or any(c not in '0123456789abcdef' for c in value):raise RegistryError('SHA256 required')
    return value

def probability_pair(home,away):
    if any(isinstance(x,bool) or not isinstance(x,(float,int)) or not math.isfinite(x) or not 0<x<1 for x in [home,away]):raise RegistryError('finite open-interval probabilities required')
    if not math.isclose(home+away,1,rel_tol=0,abs_tol=1e-10):raise RegistryError('home and away probabilities must sum to one')

def source(value):
    if not isinstance(value,dict) or not isinstance(value.get('url'),str) or not value['url'].startswith('https://'):raise RegistryError('HTTPS source provenance required')
    hashvalue(value.get('sha256'));return value

class Registry:
    def __init__(self,path,*,mode='operational_testing',clock=None):
        if mode not in {'fixture','operational_testing'}:raise RegistryError('prospective activation is disabled in Phase 2D')
        if clock is not None and mode!='fixture':raise RegistryError('clock injection is fixture-only')
        self.path=Path(path).resolve();self.mode=mode;self._clock=clock or (lambda:datetime.now(timezone.utc))
        # Existing/public ledgers cannot be opened or migrated through this API.
        repo=Path(__file__).resolve().parents[2]
        if self.path==repo or repo in self.path.parents or any((p/'.git').exists() for p in self.path.parents if str(p) not in {'/','/tmp','/workspace'}) or self.path.suffix not in {'.sqlite','.db'}:raise RegistryError('database must be outside repository/public records')
        if mode=='operational_testing' and not any(p.name in {'research-shadow','bp-phase2d-data'} for p in self.path.parents):raise RegistryError('operational tests require isolated research-shadow storage namespace')
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with (self.path.parent/(self.path.name+'.init.lock')).open('a+b') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            self._initialize()
    def _initialize(self):
        if self.path.exists() and self.path.stat().st_size:
            # Reject foreign databases read-only, before changing journal modes.
            try:
                with sqlite3.connect(f'file:{self.path.as_posix()}?mode=ro',uri=True) as probe:
                    version=probe.execute('SELECT version FROM metadata WHERE singleton=1').fetchone()[0]
            except (sqlite3.DatabaseError,TypeError) as e:raise RegistryError('not an isolated shadow registry') from e
            if version!=SCHEMA:raise RegistryError('registry schema mismatch; never migrate silently')
        with self._connect() as c:
            present=c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            if present:
                try:version=c.execute('SELECT version FROM metadata').fetchone()[0]
                except sqlite3.DatabaseError as e:raise RegistryError('not an isolated shadow registry') from e
                if version!=SCHEMA:raise RegistryError('registry schema mismatch; never migrate silently')
            c.executescript('''
            CREATE TABLE IF NOT EXISTS metadata(singleton INTEGER PRIMARY KEY CHECK(singleton=1),version TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS cohorts(id TEXT PRIMARY KEY,payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS schedules(id TEXT PRIMARY KEY,game_id TEXT NOT NULL,semantic_hash TEXT NOT NULL,payload TEXT NOT NULL,UNIQUE(game_id,semantic_hash));
            CREATE TABLE IF NOT EXISTS eligible_games(id TEXT PRIMARY KEY,cohort_id TEXT NOT NULL,game_id TEXT NOT NULL,payload TEXT NOT NULL,UNIQUE(cohort_id,game_id));
            CREATE TABLE IF NOT EXISTS predictions(id TEXT PRIMARY KEY,cohort_id TEXT NOT NULL,game_id TEXT NOT NULL,model_id TEXT NOT NULL,model_version TEXT NOT NULL,cutoff_at TEXT NOT NULL,revision INTEGER NOT NULL,payload TEXT NOT NULL,UNIQUE(game_id,model_id,model_version,cutoff_at));
            CREATE UNIQUE INDEX IF NOT EXISTS one_original ON predictions(game_id,model_id,model_version) WHERE revision=0;
            CREATE UNIQUE INDEX IF NOT EXISTS one_revision_number ON predictions(game_id,model_id,model_version,revision);
            CREATE TABLE IF NOT EXISTS blocks(id TEXT PRIMARY KEY,cohort_id TEXT NOT NULL,game_id TEXT NOT NULL,semantic_hash TEXT NOT NULL,payload TEXT NOT NULL,UNIQUE(cohort_id,game_id,semantic_hash));
            CREATE TABLE IF NOT EXISTS grades(id TEXT PRIMARY KEY,game_id TEXT NOT NULL,semantic_hash TEXT NOT NULL,payload TEXT NOT NULL,UNIQUE(game_id,semantic_hash));
            ''')
            c.execute('INSERT OR IGNORE INTO metadata VALUES(1,?)',(SCHEMA,))
            for table in ('metadata',)+TABLES:
                c.execute(f"CREATE TRIGGER IF NOT EXISTS immutable_{table}_update BEFORE UPDATE ON {table} BEGIN SELECT RAISE(ABORT,'append-only registry'); END")
                c.execute(f"CREATE TRIGGER IF NOT EXISTS immutable_{table}_delete BEFORE DELETE ON {table} BEGIN SELECT RAISE(ABORT,'append-only registry'); END")
    def _connect(self):
        c=sqlite3.connect(self.path,timeout=20);c.execute('PRAGMA busy_timeout=20000');c.execute('PRAGMA journal_mode=WAL');c.execute('PRAGMA synchronous=FULL');return c
    @contextmanager
    def _transaction(self):
        c=self._connect()
        try:
            c.execute('BEGIN IMMEDIATE');yield c;c.commit()
        except sqlite3.IntegrityError as e:c.rollback();raise Conflict(str(e)) from e
        except BaseException:c.rollback();raise
        finally:c.close()
    def _now(self):return clockstr(self._clock())
    @staticmethod
    def _one(c,table,where,params):
        r=c.execute(f'SELECT payload FROM {table} WHERE {where} ORDER BY rowid DESC LIMIT 1',params).fetchone()
        return json.loads(r[0]) if r else None
    def create_cohort(self,config):
        d=dict(config)
        if d.get('activation_approved') is not False:raise RegistryError('new cohorts must remain explicitly inactive')
        for k in ['cohort_id','model_id','model_version']:identity(d.get(k))
        if d.get('sport') not in SPORTS:raise RegistryError('unsupported sport')
        hashvalue(d.get('model_artifact_sha256'))
        if d.get('classification',self.mode)!=self.mode:raise RegistryError('classification must match isolated registry mode')
        d.update(classification=self.mode,created_at=self._now(),schema=SCHEMA)
        with self._transaction() as c:c.execute('INSERT INTO cohorts VALUES(?,?)',(d['cohort_id'],canonical(d)))
        return d
    def observe_game(self,game):
        d=dict(game)
        if 'observed_at' in d:raise RegistryError('observation clock is recorded at actual intake')
        for k in ['game_id','home_id','away_id']:identity(d.get(k))
        if d.get('sport') not in SPORTS or d.get('identity_status')!='verified' or d['home_id']==d['away_id']:raise RegistryError('verified ordered game identity required')
        if d.get('status') not in {'pre','live','final','postponed','canceled'}:raise RegistryError('unsupported schedule state')
        d['scheduled_start']=clockstr(d.get('scheduled_start'));source(d.get('source'));now=self._now()
        if d.get('actual_start') is not None:
            d['actual_start']=clockstr(d['actual_start'])
            if instant(d['actual_start'])>instant(now):raise RegistryError('actual start cannot be in future')
        semantic={k:d.get(k) for k in ['game_id','sport','home_id','away_id','scheduled_start','actual_start','status','identity_status']};h=sha(semantic)
        with self._transaction() as c:
            old=self._one(c,'schedules','game_id=?',(d['game_id'],))
            if old and old.get('state_sha256')==h:return old
            d.update(schedule_observation_id=str(uuid.uuid4()),observed_at=now,state_sha256=h,previous_schedule_observation_id=old['schedule_observation_id'] if old else None)
            transition=sha({'state':h,'previous':d['previous_schedule_observation_id']})
            c.execute('INSERT INTO schedules VALUES(?,?,?,?)',(d['schedule_observation_id'],d['game_id'],transition,canonical(d)))
        return d
    def register_eligible(self,cohort_id,game_id):
        with self._transaction() as c:
            cohort=self._one(c,'cohorts','id=?',(cohort_id,));game=self._one(c,'schedules','game_id=?',(game_id,))
            if not cohort or not game or cohort['sport']!=game['sport']:raise RegistryError('cohort and matching verified schedule required')
            existing=self._one(c,'eligible_games','cohort_id=? AND game_id=?',(cohort_id,game_id))
            if existing:return existing
            d={'cohort_id':cohort_id,'game_id':game_id,'sport':cohort['sport'],'eligible_at':self._now(),'classification':self.mode}
            c.execute('INSERT INTO eligible_games VALUES(?,?,?,?)',(str(uuid.uuid4()),cohort_id,game_id,canonical(d)));return d
    def _eligible(self,c,cohort_id,game_id):
        cohort=self._one(c,'cohorts','id=?',(cohort_id,));elig=self._one(c,'eligible_games','cohort_id=? AND game_id=?',(cohort_id,game_id))
        if not cohort or not elig:raise RegistryError('registered eligible game/cohort required')
        return cohort
    def record_block(self,record):
        d=dict(record)
        for k in ['cohort_id','game_id','reason']:identity(d.get(k))
        if 'created_at' in d:raise RegistryError('block clock cannot be caller supplied')
        with self._transaction() as c:
            cohort=self._eligible(c,d['cohort_id'],d['game_id']);d.update(model_id=cohort['model_id'],classification=self.mode)
            latest_prediction=self._one(c,'predictions','cohort_id=? AND game_id=?',(d['cohort_id'],d['game_id']))
            d['latest_prediction_id']=latest_prediction['prediction_id'] if latest_prediction else None
            semantic={k:v for k,v in d.items() if k not in {'created_at','block_id'}};h=sha(semantic)
            old=self._one(c,'blocks','cohort_id=? AND game_id=?',(d['cohort_id'],d['game_id']))
            if old and old.get('state_sha256')==h:return old
            d.update(block_id=str(uuid.uuid4()),created_at=self._now(),state_sha256=h,previous_block_id=old['block_id'] if old else None)
            transition=sha({'state':h,'previous':d['previous_block_id']})
            c.execute('INSERT INTO blocks VALUES(?,?,?,?,?)',(d['block_id'],d['cohort_id'],d['game_id'],transition,canonical(d)));return d
    def record_prediction(self,record):
        d=dict(record)
        if any(k in d for k in ['created_at','prediction_id','revision','original_prediction_id','scheduled_start','predicted_winner','classification','activation_approved','final_result','graded_at']):raise RegistryError('registry-generated fields cannot be supplied')
        cutoff=clockstr(d.get('cutoff_at'));d['cutoff_at']=cutoff
        probability_pair(d.get('p_home'),d.get('p_away'))
        if d.get('calibrated_p_home') is not None or d.get('calibrated_p_away') is not None:
            if d.get('calibration_validation_status')!='separately_validated':raise RegistryError('calibration must be separately validated')
            probability_pair(d.get('calibrated_p_home'),d.get('calibrated_p_away'));hashvalue(d.get('calibration_artifact_sha256'))
        if d.get('input_validation_status')!='verified' or d.get('missingness_status') not in {'complete','validated_fallback'}:raise RegistryError('valid inputs or documented validated fallback required')
        if d['missingness_status']=='validated_fallback' and not d.get('fallback_evidence'):raise RegistryError('validated fallback evidence required')
        hashvalue(d.get('model_artifact_sha256'));hashvalue(d.get('feature_manifest_sha256'))
        obs=d.get('source_observations')
        if not isinstance(obs,list) or not obs:raise RegistryError('source observations required')
        for o in obs:
            identity(o.get('observation_id'));hashvalue(o.get('sha256'))
            instant(o.get('first_observed_at'))
            if (o.get('publication_at') is not None or o.get('publication_time') is not None) and not o.get('publication_evidence'):raise RegistryError('publication claim needs source evidence')
        with self._transaction() as c:
            # Writer wait time cannot preserve a now-expired pre-lock cutoff.
            now=self._now()
            if instant(now)>instant(cutoff):raise RegistryError('prediction arrived after cutoff')
            for o in obs:
                for key in ['first_observed_at','acquisition_at','publication_at','revision_at','acquisition_time','publication_time','revision_time']:
                    if o.get(key) is not None and instant(o[key])>instant(now):raise RegistryError('future source knowledge')
            cohort=self._eligible(c,d.get('cohort_id'),d.get('game_id'))
            for k in ['model_id','model_version','model_artifact_sha256']:
                if d.get(k)!=cohort[k]:raise RegistryError('locked cohort model mismatch')
            games=[json.loads(r[0]) for r in c.execute('SELECT payload FROM schedules WHERE game_id=? ORDER BY rowid',(d['game_id'],))]
            if not games:raise RegistryError('schedule missing')
            current=games[-1];pairs={(g['home_id'],g['away_id']) for g in games}
            if len(pairs)!=1 or (d.get('home_id'),d.get('away_id'))!=next(iter(pairs)):raise RegistryError('changed opponent or ordered identity conflict')
            if any(g['status'] in {'live','final'} or g.get('actual_start') for g in games):raise RegistryError('game already started')
            if current['status']!='pre':raise RegistryError('postponed/canceled game blocked')
            earliest=min(instant(g['scheduled_start']) for g in games)
            if instant(now)>=earliest or instant(cutoff)>=earliest:raise RegistryError('cutoff/creation must precede earliest known start')
            previous=self._one(c,'predictions','game_id=? AND model_id=? AND model_version=?',(d['game_id'],d['model_id'],d['model_version']))
            parent=d.get('previous_prediction_id')
            if previous:
                if parent!=previous['prediction_id'] or previous['cohort_id']!=d['cohort_id']:raise Conflict('revision must append latest same-cohort prediction')
                if instant(cutoff)<=instant(previous['cutoff_at']):raise Conflict('revision cutoff must advance')
                revision=previous['revision']+1;original=previous['original_prediction_id']
            else:
                if parent:raise RegistryError('revision parent does not exist')
                revision=0;original=None
            pid=str(uuid.uuid4());d.update(prediction_id=pid,created_at=now,scheduled_start=current['scheduled_start'],revision=revision,previous_prediction_id=parent,original_prediction_id=original or pid,predicted_winner=d['home_id'] if d['p_home']>=.5 else d['away_id'],classification=self.mode,sport=cohort['sport'])
            d['prediction_sha256']=sha(d)
            c.execute('INSERT INTO predictions VALUES(?,?,?,?,?,?,?,?)',(pid,d['cohort_id'],d['game_id'],d['model_id'],d['model_version'],cutoff,revision,canonical(d)))
            return d
    def grade(self,game_id,result):
        d=dict(result)
        if 'graded_at' in d or 'grade_id' in d:raise RegistryError('grading clock/ID are generated')
        if d.get('status')!='final' or d.get('identity_status')!='verified':raise RegistryError('verified final-only grading')
        source(d.get('source'))
        for k in ['home_score','away_score']:
            if isinstance(d.get(k),bool) or not isinstance(d.get(k),int) or d[k]<0:raise RegistryError('nonnegative integer final scores required')
        with self._transaction() as c:
            game=self._one(c,'schedules','game_id=?',(game_id,))
            if not game or (d.get('home_id'),d.get('away_id'))!=(game['home_id'],game['away_id']):raise RegistryError('grade ordered identity mismatch')
            earliest=min(instant(json.loads(r[0])['scheduled_start']) for r in c.execute('SELECT payload FROM schedules WHERE game_id=?',(game_id,)))
            if instant(self._now())<earliest:raise RegistryError('final result cannot precede scheduled game')
            semantic={k:d[k] for k in ['home_id','away_id','home_score','away_score','status']};h=sha(semantic)
            previous=self._one(c,'grades','game_id=?',(game_id,))
            if previous and all(previous[k]==d[k] for k in ['home_id','away_id','home_score','away_score','status']):return previous
            if previous:
                if not d.get('correction_reason') or not d.get('correction_evidence'):raise RegistryError('official correction provenance required')
                if d['source']['sha256']==previous['source']['sha256']:raise RegistryError('correction needs new source evidence')
            d.update(grade_id=str(uuid.uuid4()),game_id=game_id,graded_at=self._now(),previous_grade_id=previous['grade_id'] if previous else None)
            # A genuine later official reversal back to an earlier score is another
            # correction, not an erase. Disambiguate by previous grade ID.
            h=sha({'score':semantic,'previous':d['previous_grade_id']}) if previous else h
            d['grade_sha256']=sha(d)
            c.execute('INSERT INTO grades VALUES(?,?,?,?)',(d['grade_id'],game_id,h,canonical(d)));return d
    def export_snapshot(self):
        uri=f'file:{self.path.as_posix()}?mode=ro'
        with sqlite3.connect(uri,uri=True) as c:
            c.execute('BEGIN')
            out={table:[json.loads(r[0]) for r in c.execute(f'SELECT payload FROM {table} ORDER BY rowid')] for table in TABLES}
            c.commit()
        return {'schema':SCHEMA,'classification':self.mode,'activation_enabled':False,**out}
