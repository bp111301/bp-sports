"""Rebuild local CBB validated/features layers from cached source receipts."""
from pathlib import Path
import json,hashlib,collections,subprocess,importlib.util
import pandas as pd
from features import normalize_event,rolling_features
ROOT=Path(__file__).resolve().parents[3];CACHE=Path('/workspace/bp-phase2b-data/cbb');OUT=ROOT/'reports/bp_sports_2_0_phase2b/evidence/cbb';OUT.mkdir(parents=True,exist_ok=True)
def run():
 receipts=json.loads((CACHE/'historical_receipts.json').read_text());rows=[]
 for receipt in receipts:
  raw=Path(receipt['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==receipt['sha256']
  for event in json.loads(raw)['events']:
   r=normalize_event(event);day=pd.Timestamp(r['event_time']);r['season']=day.year+1 if day.month>=7 else day.year;r['source_hash']=receipt['sha256'];rows.append(r)
 ids=[r['event_id'] for r in rows];duplicates=len(ids)-len(set(ids))
 if duplicates:raise ValueError('Duplicate event source observations need explicit revision selection')
 features=rolling_features(rows)
 pd.DataFrame(rows).to_parquet(CACHE/'validated_v1.parquet',index=False);pd.DataFrame(features).to_parquet(CACHE/'features_v1.parquet',index=False)
 groups=[]
 for field in ['season','venue_class','reported_neutral','conference_game']:
  for value,n in collections.Counter(str(r[field]) for r in rows).items():groups.append({'dimension':field,'value':value,'games':n})
 for field,fn in [('month',lambda r:r['event_time'][:7]),('team',None)]:
  counts=collections.Counter(fn(r) for r in rows) if fn else collections.Counter(t for r in rows for t in [r['home_id'],r['away_id']])
  groups.extend({'dimension':field,'value':k,'games':n} for k,n in counts.items())
 summary={'new_historical_games':len(rows),'seasons':sorted(set(r['season'] for r in rows)),'teams':len(set(t for r in rows for t in [r['home_id'],r['away_id']])),'duplicate_rows':duplicates,'invalid_identity_rows':0,'timestamp_complete':1.0,'publication_timestamp_complete':0.0,'venue_id_missingness':sum(not r['venue_id'] for r in rows)/len(rows),'independently_validated_venue_class_missingness':sum(r['venue_class']=='unknown' for r in rows)/len(rows),'prior_game_feature_rows':sum(r['home_prior_games']>0 and r['away_prior_games']>0 for r in features),'source_coverage_note':'Eight sampled November dates; not full-season schedule coverage','model_prediction_coverage':'not measured; no predictions generated','eligibility':'B limited retrospective research; C publication/roster/starter transitions require future capture','raw_bytes':sum(x['bytes'] for x in receipts),'readiness':[{'family':'prior-game team scoring/rest','grade':'B','constraint':'sampled earlier-date reconstruction; incomplete schedules make rest a lower-information proxy, not exact official rest'},{'family':'venue consistency and neutral flag','grade':'B','constraint':'provider IDs/flags retained; independent historical affiliation absent; strictclassunknown'},{'family':'player continuity','grade':'C','constraint':'two incident box samples insufficient prior-player history or pregame roster evidence'},{'family':'opponent-adjusted efficiency','grade':'C','constraint':'complete earlier opponent histories not acquired; do not call points mean adjusted efficiency'}]}
 (OUT/'coverage.json').write_text(json.dumps(summary,indent=2));(OUT/'coverage_dimensions.json').write_text(json.dumps(groups,indent=2));(OUT/'source_receipts.json').write_text(json.dumps(receipts,indent=2))
 incidents=[];probes=json.loads((CACHE/'probes.json').read_text());refs=json.loads((ROOT/'reports/bp_sports_2_0_phase2/evidence/pinned_refs.json').read_text());ledger=json.loads(subprocess.check_output(['git','show',refs['cbb-v1-research']+':data/cbb/prospective/prediction_ledger.json'],cwd=ROOT))
 players=[]
 for receipt in probes[3:5]:
  d=json.loads((CACHE/receipt['sha256']).read_text());c=d['header']['competitions'][0];gid=str(c['id']);saved=next((r for r in ledger if str(r['game_id'])==gid),None);provider={p['homeAway']:str(p['id']) for p in c['competitors']};incidents.append({'event_id':gid,'provider_ordered_ids':provider,'saved_ordered_ids':{'home':str(saved['home_team_id']),'away':str(saved['away_team_id'])} if saved else None,'venue':d.get('gameInfo',{}).get('venue',{}).get('id'),'neutral_flag':c.get('neutralSite'),'raw_hash':receipt['sha256'],'status':'unresolved; current provider schedule/box does not establish historical feature ownership; no quarantine cleared'})
  for team in d.get('boxscore',{}).get('players',[]):
   for table in team.get('statistics',[]):
    labels=table.get('labels',[])
    for athlete in table.get('athletes',[]):players.append({'event_id':gid,'team_id':str(team['team']['id']),'player_id':str(athlete['athlete']['id']),'stats':dict(zip(labels,athlete.get('stats',[]))),'classification':'postgame profile source only; never projected starter/minutes'})
 pd.DataFrame(players).assign(stats=lambda x:x.stats.map(json.dumps)).to_parquet(CACHE/'postgame_player_profiles_sample.parquet',index=False);(OUT/'incidents.json').write_text(json.dumps(incidents,indent=2));(OUT/'player_sample_quality.json').write_text(json.dumps({'rows':len(players),'canonical_player_ids':len(set(p['player_id'] for p in players)),'identity_mapping':'exact ESPN athlete IDs, no name joins','roster_continuity_ready':False,'future_actual_minutes_as_feature':False},indent=2))
 manifest=[]
 for p in CACHE.glob('*.parquet'):manifest.append({'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'storage':'local only, redistribution not assumed'})
 (OUT/'dataset_manifest.json').write_text(json.dumps(manifest,indent=2));print(json.dumps(summary))
if __name__=='__main__':run()
