"""Refresh derived coverage against independent official schedules, not a model run.

Trust is conservative: provider IDs, exact mapped team identities and kickoff must
agree. Ambiguous name/date matches are never accepted. No retrospective lineage
is imported. Failures persist as semantic health states before returning failure.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from pathlib import Path
import argparse
import csv
import hashlib
import io
import json
import math
import sys
from urllib.request import Request, urlopen
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from preview_data import team
from nba_primary import merge, BASE_HASH, INJURY_HASH
from prediction_history import timestamp, accept_prediction
from pipeline.build_prediction_registry import build, write_changed

RAW = 'https://raw.githubusercontent.com/bp111301/bp-sports/'
ROUTES = {'NFL':'football/nfl','CFB':'football/college-football','NBA':'basketball/nba','CBB':'basketball/mens-college-basketball'}
SOURCES = {'NFL':('main','data/ledger/prediction_ledger.csv'),
 'CFB':('main','data/cfb/ledger/prediction_ledger.csv'),
 'NHL':('nhl-v1-research','data/nhl/v2_research/prediction_ledger.csv'),
 'NBA':('nba-v1-research','data/nba/prospective/dashboard.json'),
 'CBB':('cbb-v1-research','data/cbb/prospective/dashboard.json')}
LIMIT = 24 * 1024 * 1024


def fetch(url):
    with urlopen(Request(url, headers={'User-Agent':'BP-Sports-Coverage/1.0'}), timeout=25) as response:
        raw = response.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError('Source payload exceeds declared 24 MiB bound')
    return raw


def get_json(url, read=fetch):
    return json.loads(read(url))


def official_schedule(sport, now, read=fetch):
    start = timestamp(now).date()
    games = {}
    for day in (start + timedelta(days=i) for i in range(-2, 8)):
        if sport == 'NHL':
            url = 'https://api-web.nhle.com/v1/score/' + day.isoformat()
            for g in get_json(url, read).get('games', []):
                h, a = g['homeTeam'], g['awayTeam']
                status = {'OFF':'final','FINAL':'final','LIVE':'live','CRIT':'live','PPD':'postponed','SUSP':'suspended'}.get(g['gameState'],'scheduled')
                games[str(g['id'])] = dict(sport=sport, game_id=str(g['id']), provider_event_id=str(g['id']),
                    home_id=str(h['id']), away_id=str(a['id']), home_team=h['abbrev'], away_team=a['abbrev'],
                    start_time=g['startTimeUTC'], supported=g.get('gameType') == 2, season_type=g.get('gameType'),
                    identity_status='verified', source=url, status=status, home_score=h.get('score'), away_score=a.get('score'))
            continue
        url = 'https://site.api.espn.com/apis/site/v2/sports/' + ROUTES[sport] + '/scoreboard?dates=' + day.strftime('%Y%m%d') + '&limit=1000'
        if sport == 'CFB': url += '&groups=80'
        if sport == 'CBB': url += '&groups=50'
        payload = get_json(url, read)
        if 'events' not in payload or len(payload['events']) >= 1000:
            raise ValueError('Missing or potentially truncated official event list')
        for event in payload['events']:
            competitions = event.get('competitions', [])
            if len(competitions) != 1: raise ValueError('Ambiguous official event competitions')
            c = competitions[0]
            opponents = {t['homeAway']: t for t in c['competitors']}
            h, a = opponents['home']['team'], opponents['away']['team']
            season_type = event.get('season', {}).get('type')
            state = c['status']['type']
            status = 'final' if state.get('completed') else 'live' if state.get('state') == 'in' else 'scheduled'
            for word in ('postponed', 'canceled', 'cancelled', 'suspended'):
                if word.upper() in state.get('name','').upper(): status = 'cancelled' if word in ('canceled','cancelled') else word
            def name(t):
                return team(sport, t.get('location',t.get('displayName'))) if sport=='CFB' else team(sport,t['displayName']) if sport=='CBB' else team(sport,t['abbreviation'])
            # College group filters enumerate the supported division; nonregular
            # games remain explicitly visible but outside frozen production scope.
            games[str(event['id'])] = dict(sport=sport, game_id=str(event['id']), provider_event_id=str(event['id']),
                home_id=str(h['id']), away_id=str(a['id']), home_team=name(h), away_team=name(a),
                start_time=c['date'], neutral_site=bool(c.get('neutralSite')), supported=season_type==2,
                season_type=season_type, identity_status='verified', source=url, status=status,
                scope_reason='Regular-season division scope' if season_type==2 else 'Outside frozen regular-season scope',
                home_score=opponents['home'].get('score'), away_score=opponents['away'].get('score'))
            if sport in ('CFB','CBB') and season_type==2:
                # A scoreboard group includes cross-division opponents. It does
                # not independently certify both teams as frozen-model eligible.
                groups=[str(t.get('groups',{}).get('id','')) for t in (h,a)]
                eligible=all(g=='80' for g in groups) if sport=='CFB' else False
                games[str(event['id'])]['supported']=True if eligible else None
                games[str(event['id'])]['scope_reason']='Both-team frozen division eligibility requires verification'
    return list(games.values())


def verify_cbb_scope(games, now, read=fetch):
    """Reuse frozen producer eligibility rules against an independent schedule.

    Exact provider event ID, ordered canonical IDs and kickoff must agree before
    accepting conference/division metadata. Missing games remain scope unknown.
    """
    import pandas as pd
    season=timestamp(now).year + (timestamp(now).month >= 7)
    url='https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_mens_college_basketball_schedules/mbb_schedule_'+str(season)+'.parquet'
    raw=read(url)
    if len(raw)<8 or raw[:4]!=b'PAR1' or raw[-4:]!=b'PAR1':
        raise ValueError('Invalid CBB scope schedule envelope')
    frame=pd.read_parquet(io.BytesIO(raw))
    def ident(value): return str(int(value)) if pd.notna(value) else ''
    grouped={}
    for row in frame.to_dict('records'):
        grouped.setdefault(ident(row['game_id']),[]).append(row)
    for game in games:
        matches=grouped.get(game['provider_event_id'],[])
        if len(matches)!=1: continue
        row=matches[0]
        if (ident(row['home_id']),ident(row['away_id'])) != (game['home_id'],game['away_id']): continue
        try:
            if abs((timestamp(row['date'])-timestamp(game['start_time'])).total_seconds())>60: continue
        except (ValueError,TypeError): continue
        if game.get('season_type')!=2: continue
        if str(row.get('away_non_div1_team')).lower()=='true':
            game['supported']=False
            game['scope_reason']='Frozen CBB model excludes non-Division-I opposition'
        elif pd.notna(row.get('home_conference_id')) and pd.notna(row.get('away_conference_id')):
            game['supported']=True
            game['scope_reason']='Both canonical teams have known conferences in frozen producer schedule'
        game['scope_source']=dict(uri=url,sha256=hashlib.sha256(raw).hexdigest())
    return games


def normalize_nfl_snapshots(rows):
    """Select the first frozen forecast per canonical local game, without writes.

    Repeated scheduled captures are expected. Only identical ordered identities
    and the one known frozen model may share a group. Conflicts retain every row
    with an explicit quarantine marker so reconciliation cannot hide them.
    """
    grouped={}
    for row in rows:
        grouped.setdefault(str(row.get('game_id','')),[]).append(row)
    result=[]
    frozen='BP_V4_2026_FROZEN_20261005'
    for gid, snapshots in grouped.items():
        reason=None
        signatures=set()
        captures={}
        for row in snapshots:
            signatures.add(tuple(str(row.get(k,'')) for k in
                ('home_team','away_team','home_id','away_id','home_team_id','away_team_id')))
            versions=[str(row[k]) for k in ('model_version','bundle_version','bundle_sha256') if row.get(k)]
            if not gid or any(version!=frozen for version in versions):
                reason='Conflicting or unknown NFL frozen model identity'
            try:
                captured=timestamp(row['captured_at_utc'])
                confidence=float(row['v4_adjusted_confidence'])
                if not math.isfinite(confidence) or not 0<=confidence<=1 or row['v4_pick'] not in (row['home_team'],row['away_team']):
                    raise ValueError('Invalid forecast')
                signature=(row['v4_pick'],confidence)
                if captured in captures and captures[captured]!=signature:
                    reason='Conflicting NFL forecasts share a capture timestamp'
                captures[captured]=signature
            except (ValueError,TypeError,KeyError):
                reason='Invalid NFL saved forecast capture or probability'
        if len(signatures)!=1:
            reason='Conflicting NFL saved opponent identities or orientation'
        if reason:
            result.extend(dict(row,_snapshot_conflict=reason) for row in snapshots)
        else:
            result.append(dict(min(snapshots,key=lambda row:timestamp(row['captured_at_utc']))))
    return result


def saved_feed(sport, read=fetch):
    branch, path = SOURCES[sport]
    url = RAW + branch + '/' + path
    raw = read(url)
    if path.endswith('.csv'):
        rows = list(csv.DictReader(io.StringIO(raw.decode())))
        if sport=='NFL':
            rows=normalize_nfl_snapshots(rows)
            from game_status import nfl_saved_start
            availability=get_json(RAW+'main/data/current/nfl_availability.json',read)
            for r in rows:
                value=nfl_saved_start(r['game_id'],r['home_team'],r['away_team'],availability)
                if str(value)!='NaT': r['kickoff_utc']=value.isoformat()
                entry=availability.get('games',{}).get(str(r['game_id']),{})
                latest=entry.get('latest_forecast',{})
                if entry.get('qb_review_required'):
                    r['_input_blocked_reason']='Current official quarterback input requires review'
                if not entry.get('qb_review_required') and latest and latest.get('bundle_version')=='BP_V4_2026_FROZEN_20261005' and str(latest.get('qb_input_review_required')).lower()=='false' and latest.get('home_team')==r['home_team'] and latest.get('away_team')==r['away_team']:
                    try:
                        checked=timestamp(latest['availability_checked_at_utc'])
                        capture=timestamp(latest['captured_at_utc'])
                        if checked<=capture<timestamp(r['kickoff_utc']):
                            original=dict(r)
                            r.update(latest,_original=original,_source_uri=RAW+'main/data/current/nfl_availability.json')
                    except (ValueError,TypeError,KeyError): pass
    else:
        payload = json.loads(raw)
        if sport == 'NBA':
            injury = get_json(RAW+'nba-v2-challenger/data/nba/availability-shadow/primary.json', read)
            payload = merge(payload, injury)
        expected = {'NBA':BASE_HASH,'CBB':'fd48f7435e1eee549c9890c2d0167ef9b9dc1f68608ccd170ac72e0a7fd6c163'}
        if sport in expected and payload.get('bundle_sha256') != expected[sport]:
            raise ValueError('Saved feed frozen model identity mismatch')
        rows = payload.get('predictions', [])
    if sport=='NHL':
        rows = [r for r in rows if r.get('candidate')=='reference_control']
        if any(r.get('bundle_sha256') != 'd60b32b93d795cc0905f626489720640eeb4691002b40aa6b2b38440953d5cbe' for r in rows):
            raise ValueError('NHL frozen model identity mismatch')
    if sport=='CFB':
        display_url = RAW+'main/data/cfb/input_receipts/display_forecasts.json'
        display_raw = read(display_url)
        display = json.loads(display_raw).get('games', {})
        for row in rows:
            latest = display.get(str(row['game_id']))
            if latest and latest.get('input_validation_status')=='valid' and latest.get('home_team')==row.get('home_team') and latest.get('away_team')==row.get('away_team'):
                try:
                    if not timestamp(latest['captured_at_utc'])<=timestamp(latest['observed_at_utc'])<timestamp(latest['kickoff_utc']): continue
                except (ValueError,TypeError,KeyError): continue
                original=dict(row)
                row.update(_original=original,_source_observed_at=latest['observed_at_utc'],_source_uri=display_url,input_validation_status=latest['input_validation_status'], home_win_prob=latest['home_win_prob'], snapshot_created_utc=latest['captured_at_utc'],
                           bundle_sha256=latest.get('bundle_sha256'), receipt_sha256=latest.get('receipt_sha256'))
    return rows, dict(uri=url, sha256=hashlib.sha256(raw).hexdigest())


def reconcile(sport, schedule, rows, provenance, now):
    """Map only verified provider event IDs or a unique exact pair/kickoff.

    NFL local IDs have no official provider event ID, so a verified kickoff is
    mandatory. Missing NFL kickoff remains a blocked identity, never inferred.
    """
    predictions, observations = [], []
    if sport=='NFL':
        # Also support callers supplying raw ledger rows directly. Already
        # overlaid rows preserve their original capture for ordering.
        grouped={}
        for row in rows:
            grouped.setdefault(str(row.get('game_id','')),[]).append(row)
        normalized=[]
        for items in grouped.values():
            if any(r.get('_snapshot_conflict') for r in items):
                normalized.extend(items)
            else:
                originals=[r.get('_original',r) for r in items]
                checked=normalize_nfl_snapshots(originals)
                overlay_check=normalize_nfl_snapshots(items)
                if any(r.get('_snapshot_conflict') for r in overlay_check):
                    normalized.extend(dict(r,_snapshot_conflict=next(c['_snapshot_conflict'] for c in overlay_check if c.get('_snapshot_conflict'))) for r in items)
                elif any(r.get('_snapshot_conflict') for r in checked):
                    normalized.extend(dict(r,_snapshot_conflict=checked[0]['_snapshot_conflict']) for r in items)
                else:
                    earliest=checked[0]['captured_at_utc']
                    selected=next(r for r in items if r.get('_original',r)['captured_at_utc']==earliest)
                    normalized.append(selected)
        rows=normalized
    for game in schedule:
        matches = []
        for row in rows:
            if sport != 'NFL' and str(row.get('game_id')) != game['provider_event_id']: continue
            if team(sport,row.get('home_team')) != game['home_team'] or team(sport,row.get('away_team')) != game['away_team']: continue
            identity_conflict=False
            for side in ('home','away'):
                value=row.get(side+'_id') or row.get(side+'_team_id')
                if value is not None and str(value).strip():
                    try: value=str(int(float(value)))
                    except (TypeError,ValueError): value=str(value)
                    if value != game[side+'_id']: identity_conflict=True
            if identity_conflict: continue
            kickoff = row.get('schedule_kickoff_utc') or row.get('kickoff_utc') or row.get('start_time_utc')
            if not kickoff: continue
            try:
                if abs((timestamp(kickoff)-timestamp(game['start_time'])).total_seconds()) > 60: continue
            except (ValueError, TypeError): continue
            matches.append(row)
        if any(r.get('_snapshot_conflict') for r in matches):
            game['blocked_reason']=next(r['_snapshot_conflict'] for r in matches if r.get('_snapshot_conflict'))
            continue
        if len(matches) > 1:
            game['blocked_reason'] = 'Multiple saved forecasts match official event; review required'
            continue
        if not matches:
            same_id = [r for r in rows if str(r.get('game_id')) == game['provider_event_id']]
            if same_id:
                game['blocked_reason'] = 'Saved opponents or kickoff differ from official schedule; review required'
            continue
        row = matches[0]
        kickoff = row.get('schedule_kickoff_utc') or row.get('kickoff_utc') or row.get('start_time_utc')
        if sport == 'NFL': game['game_id'] = str(row['game_id'])
        try:
            confidence = float(row['v4_adjusted_confidence']) if sport=='NFL' else None
            p = confidence if sport=='NFL' and row['v4_pick']==row['home_team'] else 1-confidence if sport=='NFL' else float(row['home_win_prob'])
            captured = row.get('captured_at_utc') or row.get('snapshot_created_utc') or row.get('created_at_utc')
            if not math.isfinite(p) or not 0<=p<=1 or timestamp(captured)>=timestamp(game['start_time']) or timestamp(row.get('_source_observed_at',captured))>timestamp(now): raise ValueError('Invalid probability or capture time')
            if sport=='CFB' and row.get('input_validation_status') != 'valid':
                game['blocked_reason']='CFB saved input provenance has not passed current identity validation'
                continue
            model = INJURY_HASH if sport=='NBA' and row.get('nba_pick_source')=='injury' else row.get('bundle_sha256') or row.get('model_version') or ('BP_V4_2026_FROZEN_20261005' if sport=='NFL' else None)
            if not model: raise ValueError('Frozen model identity missing')
            pick = dict(sport=sport, game_id=game['game_id'], home_id=game['home_id'], away_id=game['away_id'],
                model_id={'NFL':'NFL_V4','CFB':'CFB_V1','NHL':'reference_control','NBA':'NBA_primary','CBB':'CBB_V1'}[sport],
                model_version=model, predicted_winner=game['home_id'] if p>=.5 else game['away_id'],
                raw_probability=max(p,1-p), prediction_timestamp=captured, source=dict(uri=row.get('_source_uri',provenance['uri']), sha256=hashlib.sha256(json.dumps({k:row.get(k) for k in ('game_id','home_team','away_team','home_win_prob','v4_adjusted_confidence','v4_pick','captured_at_utc','snapshot_created_utc','created_at_utc','receipt_sha256')},sort_keys=True).encode()).hexdigest()),
                validation_status='valid', revision_reason='Observed verified saved forecast')
            if row.get('_input_blocked_reason'):
                pick['validation_status']='under_review'
                game['blocked_reason']=row['_input_blocked_reason']
            if sport=='NHL':
                from prediction_reliability import assess_nhl_prediction
                assessment = assess_nhl_prediction(row)
                if not assessment['show_probability']:
                    pick['validation_status']='under_review'
                    game['blocked_reason']='; '.join(assessment['reasons'])
            predictions.append(pick)
            game['graded'] = row.get('status')=='settled' or row.get('settlement_status')=='final' or (sport=='CFB' and str(row.get('correct','')).lower() in ('0','1','0.0','1.0'))
            # Baseline rows observed before kickoff are real prospective records;
            # already started rows can affect coverage but never new lineage.
            if pick['validation_status']=='valid' and game.get('status')=='scheduled' and timestamp(now) < timestamp(game['start_time']):
                original=row.get('_original')
                if original:
                    original_capture=original.get('captured_at_utc') or original.get('snapshot_created_utc')
                    original_p=(float(original['v4_adjusted_confidence']) if original['v4_pick']==original['home_team'] else 1-float(original['v4_adjusted_confidence'])) if sport=='NFL' else float(original['home_win_prob'])
                    if original_capture != captured or original_p != p:
                        baseline=dict(pick,prediction_timestamp=original_capture,
                            predicted_winner=game['home_id'] if original_p>=.5 else game['away_id'],raw_probability=max(original_p,1-original_p),
                            revision_reason='Reconstructed original saved ledger; never prospective',
                            source=dict(uri=provenance['uri'],sha256=hashlib.sha256(json.dumps(original,sort_keys=True).encode()).hexdigest()))
                        observations.append(dict(snapshot=baseline,observed_at=now,actual_start=game['start_time'],saved_start=kickoff,reconstructed=True))
                observations.append(dict(snapshot=pick, observed_at=now, actual_start=game['start_time'], saved_start=kickoff))
        except (ValueError, TypeError, KeyError):
            game['blocked_reason'] = 'Saved forecast probability, capture or model metadata failed validation'
    return predictions, observations


def refresh(output, now, read=fetch):
    output = Path(output)
    schedule, predictions, observations, failures = [], [], [], []
    for sport in SOURCES:
        try:
            games = official_schedule(sport, now, read)
            if sport=='CBB': games=verify_cbb_scope(games,now,read)
            rows, source = saved_feed(sport, read)
            picks, revisions = reconcile(sport, games, rows, source, now)
            for revision in revisions:
                accept_prediction(output / sport.lower() / 'history.jsonl', revision['snapshot'],
                    observed_at=revision['observed_at'], actual_start=revision['actual_start'], saved_start=revision['saved_start'], reconstructed=revision.get('reconstructed',False))
            # Per-sport durable lineage avoids one unavailable feed blocking others.
            from prediction_history import read_events, project_history, record_result
            history = output / sport.lower() / 'history.jsonl'
            events = read_events(history)
            views = []
            for game in games:
                if game.get('status')!='final': continue
                try:
                    h,a=int(game['home_score']),int(game['away_score'])
                    if h==a: continue
                    winner=game['home_id'] if h>a else game['away_id']
                    for pick in [p for p in picks if p['game_id']==game['game_id']]:
                        view=project_history(events,now=now,**{k:pick[k] for k in ('sport','game_id','model_id','model_version')})
                        original=view['original']
                        if original:
                            record_result(history,**{k:pick[k] for k in ('sport','game_id','model_id','model_version')},
                                result_id=game['provider_event_id'], winning_team_id=winner,
                                source=game['source'],verified_at=now,
                                grade='won' if original['predicted_winner']==winner else 'lost')
                except (ValueError,KeyError,TypeError):
                    game['blocked_reason']='Final result requires verified score or correction review'
            events=read_events(history)
            for p in picks:
                view = project_history(events, now=now, **{k:p[k] for k in ('sport','game_id','model_id','model_version')})
                views.append(dict(game_id=p['game_id'], original=view['original'], current=view['current'], closing=view['closing'], result=view['result'], revision_count=len(view['revisions'])))
            registry = build_registry_local(games, picks, now)
            changed=write_changed(output / sport.lower() / 'coverage.json', registry)
            changed=write_changed(output / sport.lower() / 'projection.json', dict(schema_version=1, games=views)) or changed
            health_path=output / sport.lower() / 'health.json'
            old=json.loads(health_path.read_text()) if health_path.exists() else {}
            write_changed(health_path, dict(state='ok', reason=None,
                last_meaningful_change_at=now if changed or old.get('state')!='ok' else old.get('last_meaningful_change_at')))
        except Exception as error:
            failures.append(sport)
            write_changed(output / sport.lower() / 'health.json', dict(state='unavailable', reason=type(error).__name__, detail=str(error)[:250]))
    if failures: raise RuntimeError('Coverage refresh unavailable for: '+', '.join(failures))


def build_registry_local(games, picks, now):
    from prediction_coverage import build_registry
    return build_registry(games,picks,now=now)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default='data/reliability')
    parser.add_argument('--now', default=datetime.now(timezone.utc).isoformat())
    args=parser.parse_args()
    refresh(args.output,args.now)
