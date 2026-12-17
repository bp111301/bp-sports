from pathlib import Path
import json,hashlib,sys
import pandas as pd
sys.path.insert(0,str(Path(__file__).parent));from features import normalize,rolling
ROOT=Path(__file__).resolve().parents[3];CACHE=Path('/workspace/bp-phase2b-data/nhl');OUT=ROOT/'reports/bp_sports_2_0_phase2b/evidence/nhl';OUT.mkdir(exist_ok=True,parents=True)
rows=[];goalies=[];bad=[];man=[]
for p in sorted((CACHE/'pbp').glob('*.json')):
 if p.name.endswith('.receipt.json'):continue
 try:
  d=json.loads(p.read_text());r,g,invalid=normalize(d);rows+=r;goalies+=g
  if invalid:bad.append({'game_id':d['id'],'invalid_shot_owner':invalid})
  man.append(json.loads(p.with_suffix('.json.receipt.json').read_text()))
 except Exception as e:bad.append({'file':p.name,'error':str(e)})
d=pd.DataFrame(rows);features=rolling(rows);g=pd.DataFrame(goalies);(CACHE/'validated').mkdir(exist_ok=True);d.to_csv(CACHE/'validated/team_games.csv',index=False);features.to_csv(CACHE/'validated/features.csv',index=False);g.to_csv(CACHE/'validated/goalie_performance.csv',index=False)
coverage={'schedule_games':82,'acquired_validated_games':int(d.game_id.nunique()),'team_game_rows':len(d),'teams':int(d.team_id.nunique()),'goalie_game_rows':len(g),'unique_goalies':int(g.goalie_id.nunique()),'season':'2024–25','source_scope':'82SEA regularseason games only; not fullleague','missing_first_history_rows':int(features.shot_distance_5.isna().sum()),'SEA_usable_history':int(((features.team_id==55)&features.shot_distance_5.notna()).sum()),'features_missingness':{c:float(features[c].isna().mean()) for c in ['near_net_share_5','shot_distance_5','rest_days']},'publication_timestamp_completeness':0,'identity_invalid_rate':len(bad)/max(len(man),1),'duplicate_team_game_rate':float(d.duplicated(['team_id','game_id']).mean()),'readiness':'B limited reconstructed research; notA verifiedPIT','source_revisions':'oneobservation perpayload; revisionfrequency unknown','goalie_scenarios':{'unknown':'supported honestunknown','projected':'future timestampedcapture needed','confirmed':'future timestampedannouncement needed; postgameboxstarter forbidden'}}
(OUT/'coverage.json').write_text(json.dumps(coverage,indent=2));(OUT/'dataset_manifest.json').write_text(json.dumps({'sources':man,'outputs':[{'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in (CACHE/'validated').glob('*.csv')],'invalid':bad},indent=2));
for fields,name in [(['season'],'season'),(['team_id'],'team'),(['home'],'venue')]:d.groupby(fields).size().reset_index(name='team_game_rows').to_csv(OUT/f'coverage_by_{name}.csv',index=False)
d.assign(month=d.date.str[:7]).groupby('month').size().reset_index(name='team_game_rows').to_csv(OUT/'coverage_by_month.csv',index=False)
(OUT/'feature_inventory.json').write_text(json.dumps([{'sport':'NHL','feature':c,'source':'officialNHL PBP; raw hashes/dates in dataset_manifest','definition':definition,'missingness':coverage['features_missingness'].get(c),'publication_time':None,'classification':'research_only_retrospective','readiness':'B','live_path':'publicAPI completed-game PBP plusfutureobservedreceipts; notactive','limitation':'slicedopponenthistory; publicationvintageunknown; noxG'} for c,definition in [('near_net_share_5','mean earlier5game shot/miss/goal coordinate share within25feet ofclosest net; geometricproxy, nothighdanger/xG'),('shot_distance_5','mean earlier5game mean shot distance; excludes targetgameandentiretargetdate'),('rest_days','calendar days between prior supplied game andtarget minus1; partialhistoryflag mandatory'),('goalie_save_percentage','postgameID-validated goals/shots against; mustonlybuild pastprofile, neveractualstarter-as-pregame')]],indent=2))
print(json.dumps(coverage,indent=2))
