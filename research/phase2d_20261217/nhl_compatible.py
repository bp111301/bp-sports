"""Separately versioned current-provider-ID adapter of frozen NHL arithmetic.

Current68is distinct from historical59, never remapped. Modelweights/features unchanged.

No fitting, scheduler, production model import or public-ledger write occurs.
Current source snapshots are observed now; past publication is never inferred.
"""
from __future__ import annotations
from collections import defaultdict
from datetime import datetime,timedelta,timezone
from pathlib import Path
import hashlib,json,math
import numpy as np
import pandas as pd
from scipy.special import expit
from research.phase2c_20261217.nhl_research import CANONICAL_IDS,SHOTCOLS,stamp,event_secs,TYPES

ROOT=Path(__file__).resolve().parents[2]
FROZEN=ROOT/'reports/bp_sports_2_0_phase2c/evidence/nhl/v4'
FEATURES=['elo_diff','rest_diff','b2b_diff','goal_diff5','win_rate5','history_count_diff','neutral','sq_diff']
CONTROL=FEATURES[:-1]
ADAPTER_VERSION='nhl-phase2d-provider-compat-v1'
CURRENT_PROVIDER_IDS=frozenset([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 28, 29, 30, 52, 54, 55, 68])
IDENTITY_MANIFEST_SHA256='86a0d42a21f4146aeb57ce99ec9a724b480302380408d77f4a72e746b6d2ee04'
FINALS={'OFF','FINAL'}

class Blocked(ValueError):pass

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def clock(value):
    try:d=datetime.fromisoformat(str(value).replace('Z','+00:00'))
    except Exception as e:raise Blocked('missing/invalid aware timestamp') from e
    if d.utcoffset() is None:raise Blocked('naive timestamp')
    return d.astimezone(timezone.utc)
def day(value):return clock(value).date().isoformat()
def jsonable(value):
    if isinstance(value,np.generic):return value.item()
    if isinstance(value,dict):return {k:jsonable(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [jsonable(v) for v in value]
    return value

def verify_frozen():
    spec=json.loads((FROZEN/'candidate_specifications.json').read_text())
    checks=[]
    for s in spec['candidates']:
        p=ROOT/s['bundle_path'];actual=sha(p)
        if actual!=s['bundle_sha256']:raise Blocked('frozen candidate hash mismatch')
        checks.append({'path':s['bundle_path'],'sha256':actual})
    manifest=json.loads((FROZEN/'local_artifacts.json').read_text())
    for entry in manifest['files']:
        if sha(entry['path'])!=entry['sha256']:raise Blocked('frozen local artifact hash mismatch')
        checks.append(entry)
    ref=json.loads((ROOT/'reports/bp_sports_2_0_phase2c/evidence/code_reference.json').read_text())
    for name in ['research/phase2c_20261217/nhl_research.py','research/phase2c_20261217/nhl_supplement.py']:
        if sha(ROOT/name)!=ref['source_hashes'][name]:raise Blocked('frozen extractor/source changed')
        checks.append({'path':name,'sha256':sha(ROOT/name)})
    shot=FROZEN/'shot_logistic_weights.json';checks.append({'path':str(shot.relative_to(ROOT)),'sha256':sha(shot)})
    if json.loads(shot.read_text())['columns']!=SHOTCOLS:raise Blocked('shot model input order mismatch')
    bundle=json.loads((FROZEN/'shot_quality_bundle.json').read_text())
    if bundle['weights']['features']!=FEATURES:raise Blocked('game input order mismatch')
    return checks

def frozen_game_probability(bundle,frame):
    b=bundle['weights'];x=frame[b['features']].to_numpy(dtype=float)
    if np.isinf(x).any():raise Blocked('infinite model input')
    missing=np.isnan(x);x=np.where(missing,np.asarray(b['imputation_medians']),x)
    ix=b['missing_indicator_columns']
    if ix:x=np.column_stack([x,missing[:,ix].astype(float)])
    z=((x-np.asarray(b['mean']))/np.asarray(b['scale']))@np.asarray(b['coef'])[0]+b['intercept'][0]
    p=expit(z)
    if not np.isfinite(p).all() or (p<=0).any() or (p>=1).any():raise Blocked('invalid/saturated frozen probability; no confidence cap applied')
    return p

def frozen_shot_probability(rows):
    b=json.loads((FROZEN/'shot_logistic_weights.json').read_text())
    if not rows:return np.array([],dtype=float)
    x=pd.DataFrame(rows)[b['columns']].to_numpy(dtype=float)
    if not np.isfinite(x).all():raise Blocked('nonfinite required shot inputs')
    z=((x-np.asarray(b['scale_mean']))/np.asarray(b['scale']))@np.asarray(b['coef'])[0]+b['intercept'][0]
    p=expit(z)
    if not np.isfinite(p).all():raise Blocked('nonfinite shot probability')
    return p

def ordered_ids(game):
    try:h,a=game['homeTeam']['id'],game['awayTeam']['id']
    except Exception as e:raise Blocked('missing ordered teams') from e
    allowed=CANONICAL_IDS if game.get('season')==20242025 else CURRENT_PROVIDER_IDS if game.get('season')==20262027 else frozenset()
    if type(h) is not int or type(a) is not int or h==a or h not in allowed or a not in allowed:raise Blocked('invalid or season-unsupported canonical NHL provider team identity')
    return h,a

def schedule_identity(game):
    h,a=ordered_ids(game)
    return (int(game['id']),int(game['season']),int(game['gameType']),h,a,clock(game['startTimeUTC']).isoformat())

def validate_target(target,created_at,*,pinned=None):
    ordered_ids(target);created=clock(created_at);start=clock(target.get('startTimeUTC'))
    if target.get('gameType')!=2:raise Blocked('unsupported game type')
    if target.get('gameState') not in {'FUT','PRE'}:raise Blocked('target started/completed or unknown state')
    if target.get('gameScheduleState')!='OK':raise Blocked('postponed/rescheduled/unknown schedule state')
    if type(target.get('neutralSite')) is not bool:raise Blocked('unknown provider neutral-site flag')
    cutoff=start-timedelta(minutes=60)
    if created>cutoff or created>=start:raise Blocked('creation after T-minus60 cutoff/start')
    if pinned is not None and schedule_identity(target)!=schedule_identity(pinned):raise Blocked('changed opponent/start requires new reviewed schedule revision')
    return cutoff

def snapshot_schedule(payloads):
    games={};dates=set();starts=set();ends=set()
    for payload in payloads:
        start=payload.get('regularSeasonStartDate')
        if not start:raise Blocked('official regular-season start metadata unavailable')
        starts.add(start);week=payload.get('gameWeek',[])
        if len(week)!=7 or len({d['date'] for d in week})!=7:raise Blocked('incomplete official seven-day catalogue')
        weekdates=sorted(d['date'] for d in week)
        if (datetime.fromisoformat(weekdates[-1])-datetime.fromisoformat(weekdates[0])).days!=6:raise Blocked('calendar catalogue date gap')
        count=sum(len(d.get('games',[])) for d in week)
        if payload.get('numberOfGames')!=count:raise Blocked('catalogue declared game count mismatch')
        for d in week:
            dates.add(d['date'])
            for g in d.get('games',[]):
                if g.get('gameType')!=2:continue
                identity=schedule_identity(g);gid=identity[0]
                if gid in games:
                    old=games[gid]
                    # Scores/state/neutral differences are corrections that need a new snapshot.
                    fields=lambda x:(schedule_identity(x),x.get('gameState'),x.get('gameScheduleState'),x.get('neutralSite'),x['homeTeam'].get('score'),x['awayTeam'].get('score'))
                    if fields(old)!=fields(g):raise Blocked('conflicting source revision within current schedule snapshot')
                games[gid]=g
    if len(starts)!=1:raise Blocked('season-start metadata conflict')
    return {'games':list(games.values()),'calendar_dates':sorted(dates),'official_season_start':next(iter(starts))}

def validate_prefix(snapshot,target):
    season=target['season'];target_date=day(target['startTimeUTC']);begin=datetime.fromisoformat(snapshot['official_season_start']).date();end=datetime.fromisoformat(target_date).date();dates=set(snapshot['calendar_dates'])
    if begin>end:raise Blocked('season start after target')
    needed={(begin+timedelta(days=i)).isoformat() for i in range((end-begin).days+1)}
    if not needed<=dates:raise Blocked('missing full current-season schedule calendar; delayed Elo/history unavailable')
    g=[x for x in snapshot['games'] if x.get('season')==season and clock(x['startTimeUTC'])<clock(target['startTimeUTC']) and x['id']!=target['id']]
    for x in g:
        ordered_ids(x)
        if x.get('gameState') in FINALS:
            hs,as_=x['homeTeam'].get('score'),x['awayTeam'].get('score')
            if type(hs) is not int or type(as_) is not int or hs==as_ or min(hs,as_)<0:raise Blocked('invalid final score or completed-game tie')
        elif datetime.fromisoformat(day(x['startTimeUTC'])) < datetime.fromisoformat(target_date)-timedelta(days=1):
            # An unfinished older game may not silently vanish from strength histories.
            raise Blocked('older scheduled game incomplete/unknown; history completeness uncertain')
    return g

def eligible_history_ids(snapshot,target):
    games=validate_prefix(snapshot,target);target_date=datetime.fromisoformat(day(target['startTimeUTC']));limit=target_date-timedelta(days=1);out={}
    for team in ordered_ids(target):
        rows=[g for g in games if g.get('gameState') in FINALS and team in ordered_ids(g) and datetime.fromisoformat(day(g['startTimeUTC']))<limit]
        rows.sort(key=lambda g:(clock(g['startTimeUTC']),g['id']))
        if len(rows)<5:raise Blocked('fewer than five completed embargo-eligible prior games')
        # Frozen model source iteration within same-day ties was not independently specified.
        if len({day(g['startTimeUTC']) for g in rows})!=len(rows):raise Blocked('ambiguous same-UTC-day team history ordering')
        out[team]=[g['id'] for g in rows[-5:]]
    return out

def validate_completed_pbp(pbp,scheduled):
    if schedule_identity(pbp)!=schedule_identity(scheduled):raise Blocked('PBP event/team/start identity mismatch')
    if pbp.get('gameState') not in FINALS or pbp.get('gameType')!=2:raise Blocked('PBP is not a completed regular-season game')
    if [pbp['homeTeam'].get('score'),pbp['awayTeam'].get('score')]!=[scheduled['homeTeam'].get('score'),scheduled['awayTeam'].get('score')]:raise Blocked('official score correction conflict; refresh complete snapshot')
    if not isinstance(pbp.get('plays'),list) or not pbp['plays']:raise Blocked('missing/partial play-by-play')
    audit={'candidate_attempts':0,'unknown_geometry_or_orientation':0,'unknown_manpower':0,'known_out_of_scope_empty_net_or_strength':0,'unknown_event_context':0}
    for e in pbp['plays']:
        if e.get('typeDescKey') not in {'goal','shot-on-goal','missed-shot'} or e.get('periodDescriptor',{}).get('periodType')=='SO':continue
        audit['candidate_attempts']+=1;d=e.get('details',{});x,y=d.get('xCoord'),d.get('yCoord');side=e.get('homeTeamDefendingSide');code=e.get('situationCode')
        if not isinstance(x,(int,float)) or not isinstance(y,(int,float)) or not math.isfinite(x+y) or abs(x)>100 or abs(y)>42.5 or side not in {'left','right'}:audit['unknown_geometry_or_orientation']+=1
        if not isinstance(code,str) or len(code)!=4 or not code.isdigit():audit['unknown_manpower']+=1
        elif code[0]!='1' or code[3]!='1' or not all(3<=int(v)<=5 for v in code[1:3]):audit['known_out_of_scope_empty_net_or_strength']+=1
        if not e.get('timeInPeriod') or not e.get('periodDescriptor',{}).get('number'):audit['unknown_event_context']+=1
    if any(audit[k] for k in ['unknown_geometry_or_orientation','unknown_manpower','unknown_event_context']):raise Blocked('required shot data missing; no validated game-aggregate fallback')
    try:rows,excluded=extract_shots(pbp)
    except (ValueError,KeyError,TypeError) as e:raise Blocked('event schema/identity/context validation: '+str(e)) from e
    if not rows:raise Blocked('no eligible unblocked attempts')
    return rows,excluded,audit

def shot_summaries(pbp,*,strict_schedule=None):
    if strict_schedule is not None:rows,excluded,audit=validate_completed_pbp(pbp,strict_schedule)
    else:rows,excluded=extract_shots(pbp);audit={}
    scores=frozen_shot_probability(rows);result={}
    for team in ordered_ids(pbp):
        selected=[i for i,r in enumerate(rows) if r['team_id']==team]
        result[(pbp['id'],team)]=float(scores[selected].sum()) if selected and day(pbp['startTimeUTC'])>='2024-10-21' else None
    return result,rows,scores,excluded,audit

def chronological_features(games,sq):
    """Exact Phase2C BASE+SQ recurrence, no model fitting and no target labels."""
    ratings=defaultdict(lambda:1500.);hist=defaultdict(list);pending=[];grouped=defaultdict(list);rows=[]
    for g in games:grouped[day(g['startTimeUTC'])].append(g)
    for date,slate in sorted(grouped.items()):
        ready=[v for v in pending if datetime.fromisoformat(v['date'])<datetime.fromisoformat(date)-timedelta(days=1)]
        pending=[v for v in pending if v not in ready]
        for v in ready:
            for h,a,delta in v['updates']:ratings[h]+=delta;ratings[a]-=delta
            for t,fact in v['facts']:hist[t].append(fact)
        updates=[];facts=[]
        for g in slate:
            h,a=ordered_ids(g);neutral=g.get('neutralSite',False);profiles={}
            for team in [h,a]:
                history=hist[team]
                if not history:profiles[team]={'rest':np.nan,'b2b':0.,'gd':0.,'win':.5,'n':0.,'sq':np.nan,'source_max_date':None};continue
                recent=history[-5:];prior=[day(v['startTimeUTC']) for v in games if team in ordered_ids(v) and day(v['startTimeUTC'])<date];rest=max((datetime.fromisoformat(date)-datetime.fromisoformat(max(prior))).days-1,0) if prior else 0
                vals=[x['sq'] for x in recent if x['sq'] is not None and np.isfinite(x['sq'])]
                profiles[team]={'rest':min(rest,7),'b2b':float(rest==0),'gd':sum(x['gd'] for x in recent)/(len(recent)+3),'win':(sum(x['win'] for x in recent)+1.5)/(len(recent)+3),'n':len(history),'sq':float(np.mean(vals)) if vals else np.nan,'source_max_date':history[-1]['date']}
            hp,ap=profiles[h],profiles[a];elo=(ratings[h]-ratings[a]+(0 if neutral else 55))/400
            row={'game_id':g['id'],'date':date,'home_team_id':h,'away_team_id':a,'elo_diff':elo,'rest_diff':hp['rest']-ap['rest'],'b2b_diff':hp['b2b']-ap['b2b'],'goal_diff5':hp['gd']-ap['gd'],'win_rate5':hp['win']-ap['win'],'history_count_diff':hp['n']-ap['n'],'neutral':int(neutral),'sq_diff':hp['sq']-ap['sq'],'source_max_date_home':hp['source_max_date'],'source_max_date_away':ap['source_max_date']}
            rows.append(row)
            if g.get('gameState') in FINALS:
                hs,as_=g['homeTeam']['score'],g['awayTeam']['score'];win=int(hs>as_);p=1/(1+10**(-elo));updates.append((h,a,20*(win-p)))
                for team,gd,w in [(h,hs-as_,win),(a,as_-hs,1-win)]:facts.append((team,{'date':date,'gd':gd,'win':w,'sq':sq.get((g['id'],team))}))
        pending.append({'date':date,'updates':updates,'facts':facts})
    return pd.DataFrame(rows)

def check_receipts(receipts,created_at,max_age_hours=24):
    created=clock(created_at)
    for r in receipts:
        p=Path(r['path'])
        if sha(p)!=r['sha256']:raise Blocked('source payload hash mismatch')
        for key in ['first_observed_time','acquisition_time']:
            t=clock(r[key])
            if t>created:raise Blocked('source not known at prediction creation')
        if created-clock(r['acquisition_time'])>timedelta(hours=max_age_hours):raise Blocked('source snapshot stale; no verified fallback')
        if r.get('publication_time') and clock(r['publication_time'])>created:raise Blocked('publication after prediction')
    return True

def live_features(snapshot,pbps,target,receipts,created_at,*,pinned=None):
    cutoff=validate_target(target,created_at,pinned=pinned);check_receipts(receipts,created_at)
    history=eligible_history_ids(snapshot,target);required=set(sum(history.values(),[]));by_id={g['id']:g for g in snapshot['games']}
    if not required<=set(pbps):raise Blocked('required prior-game PBP unavailable; no validated SQ fallback')
    sq={};audits={}
    for gid in sorted(required):
        result,_,_,_,audit=shot_summaries(pbps[gid],strict_schedule=by_id[gid]);sq.update(result);audits[str(gid)]=audit
    schedule=validate_prefix(snapshot,target)
    # FUT/PRE records before the target may inform schedule/rest, never result updates.
    ordered=sorted(schedule+[target],key=lambda g:(clock(g['startTimeUTC']),g['id']))
    frame=chronological_features(ordered,sq);row=frame[frame.game_id.eq(target['id'])].copy()
    if len(row)!=1 or not np.isfinite(row[FEATURES].to_numpy(dtype=float)).all():raise Blocked('missing/nonfinite required game inputs; frozen median is not a validated live fallback')
    if (row.home_team_id==row.away_team_id).any():raise Blocked('invalid opponent identity')
    return row,{'cutoff':cutoff.isoformat(),'created_at':clock(created_at).isoformat(),'history_game_ids':{str(k):v for k,v in history.items()},'shot_game_audits':audits,'required_inputs_present':True,'unknown_target_goalie':'not required by this frozen candidate; no postgame starter proxy','calendar_policy':'target UTC day and entire previous UTC day excluded from statistical updates; prior schedule dates define rest/B2B','model_input_order':FEATURES}


def extract_shots(game):
    """Use a common feature whitelist for successful/unsuccessful attempts.

    No score, shooter goal totals, save/outcome code, goal-only strength or actual
    current goalie identity is an input. Both-goalie manpower is a declared scope
    restriction. Blocked attempts and shootouts are outside the target.
    """
    h,a=ordered_ids(game)
    date=stamp(game['startTimeUTC']).date().isoformat();rows=[];prev=None;seen=set();excluded=defaultdict(int)
    for e in sorted(game['plays'],key=lambda e:e['sortOrder']):
        key=e['eventId']
        if key in seen:raise ValueError('Duplicate event ID')
        seen.add(key)
        kind=e['typeDescKey'];d=e.get('details',{});own=d.get('eventOwnerTeamId')
        if kind not in ['goal','shot-on-goal','missed-shot'] or e['periodDescriptor'].get('periodType')=='SO':
            if kind=='blocked-shot':excluded['blocked_attempts']+=1
            prev=e;continue
        if own not in [h,a]:raise ValueError('Unknown shot team')
        x,y=d.get('xCoord'),d.get('yCoord');side=e.get('homeTeamDefendingSide');code=e.get('situationCode','')
        if not isinstance(x,(int,float)) or not isinstance(y,(int,float)) or not math.isfinite(x+y) or abs(x)>100 or abs(y)>42.5 or side not in ['left','right']:
            excluded['geometry_or_orientation']+=1;prev=e;continue
        if len(code)!=4 or not code.isdigit() or code[0]!=code[3] or code[0]!='1' or not all(3<=int(v)<=5 for v in code[1:3]):
            excluded['empty_net_or_unknown_manpower']+=1;prev=e;continue
        attack=(89 if side=='left' else -89)*(1 if own==h else -1)
        dx=abs(attack-x);distance=math.hypot(dx,y);angle=math.degrees(math.atan2(abs(y),max(dx,.1)))
        os,ps=(int(code[2]),int(code[1])) if own==h else (int(code[1]),int(code[2]))
        dt=30.;pdistance=100.;reb=0
        if prev and prev['periodDescriptor']['number']==e['periodDescriptor']['number']:
            dt=max(0,min(event_secs(e)-event_secs(prev),30))
            prevd=prev.get('details',{});px,py=prevd.get('xCoord'),prevd.get('yCoord')
            if isinstance(px,(int,float)) and isinstance(py,(int,float)) and math.isfinite(px+py):pdistance=min(math.hypot(x-px,y-py),200)
            reb=int(prev['typeDescKey'] in ['shot-on-goal','missed-shot'] and prevd.get('eventOwnerTeamId')==own and dt<=3)
        typ=d.get('shotType','other')
        row=dict(game_id=game['id'],event_id=key,date=date,team_id=own,distance=distance,angle=angle,own_skaters=os,opp_skaters=ps,period=min(int(e['periodDescriptor']['number']),4),rebound_proxy=reb,previous_dt=dt,previous_distance=pdistance,goal=int(kind=='goal'))
        for t in TYPES:row['type_'+t]=int(typ==t)
        row['type_other']=int(typ not in TYPES);rows.append(row);prev=e
    return rows,dict(excluded)


def verify_current_identity_evidence():
    path=ROOT/'reports/bp_sports_2_0_phase2d/evidence/nhl/current_identity_v1.json'
    if sha(path)!=IDENTITY_MANIFEST_SHA256:raise Blocked('current provider identity manifest changed')
    manifest=json.loads(path.read_text())
    if frozenset(manifest['provider_team_ids'])!=CURRENT_PROVIDER_IDS or len(CURRENT_PROVIDER_IDS)!=32:raise Blocked('current provider identity set invalid')
    observed={}
    for receipt in manifest['source_receipts']:
        if sha(receipt['path'])!=receipt['sha256']:raise Blocked('provider identity raw source hash mismatch')
        payload=json.loads(Path(receipt['path']).read_text())
        for d in payload['gameWeek']:
            for g in d['games']:
                if g.get('season')!=20262027 or g.get('gameType')!=2:continue
                for side in ['homeTeam','awayTeam']:
                    t=g[side]
                    if t['id'] in observed and observed[t['id']]!=t['abbrev']:raise Blocked('provider ID abbreviation conflict')
                    observed[t['id']]=t['abbrev']
    if set(observed)!=CURRENT_PROVIDER_IDS or len(set(observed.values()))!=32:raise Blocked('official current-season identity evidence incomplete')
    return manifest
