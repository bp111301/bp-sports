from pathlib import Path
import json,hashlib,sys
import pandas as pd
from features import nfl_features,cfb_schedule_features
CACHE=Path('/workspace/bp-phase2b-data/football');EV=Path('reports/bp_sports_2_0_phase2b/evidence/football')
def load(k):return pd.read_csv(json.loads((CACHE/(k+'.receipt.json')).read_text())['local_path'])
def run():
 out=CACHE/'features_v4';out.mkdir(exist_ok=False);n,q,line=nfl_features(load('nfl_schedule'),load('nfl_players2024'),load('nfl_snaps2024'));c=cfb_schedule_features(load('cfb_matchups2024'));manifest=[];quality=[]
 for sport,d in [('NFL',n),('CFB',c)]:
  f=out/(sport.lower()+'_pregame.parquet');d.to_parquet(f,index=False);manifest.append({'sport':sport,'path':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size,'rows':len(d),'games':d.game_id.nunique(),'seasons':d.season.unique().tolist(),'teams':d['team' if sport=='NFL' else 'team_id'].nunique(),'publication_complete_fraction':0,'classification':'B limited reconstructed research; not verified PIT','source_history_all_strictly_prior':bool(all(pd.Timestamp(r.source_history_max_date)<pd.Timestamp(getattr(r,'event_date',getattr(r,'date',None))) for r in d.itertuples() if r.source_history_max_date))});quality.append({'sport':sport,'missingness':{col:float(d[col].isna().mean()) for col in d.columns},'duplicates':int(d.duplicated(['game_id','team' if sport=='NFL' else 'team_id']).sum()),'source_publication_verified':False})
  for field in ['season','month','game_type','team' if sport=='NFL' else 'team_id','venue_class' if sport=='NFL' else 'neutral_site']:
   for k,g in d.groupby(field,dropna=False):quality.append({'sport':sport,'stratum':field,'value':str(k),'rows':len(g),'games':g.game_id.nunique()})
 (EV/'datasets.json').write_text(json.dumps(manifest,indent=2)+'\n');(EV/'quality_coverage.json').write_text(json.dumps(quality,indent=2)+'\n')
 raw=json.loads(Path(json.loads((CACHE/'cfb_official_incident.receipt.json').read_text())['local_path']).read_text());competition=raw['header']['competitions'][0];ordered=[{'side':t['homeAway'],'team_id':t['team']['id'],'name':t['team']['displayName']} for t in competition['competitors']];(EV/'cfb_identity_incident.json').write_text(json.dumps({'event_id':'401869534','official_competitors':ordered,'neutral':competition.get('neutralSite'),'kickoff':competition.get('date'),'conclusion':'Confirms official ordered schedule only; original feature ownership not proven; quarantine NOT cleared','raw_sha256':json.loads((CACHE/'cfb_official_incident.receipt.json').read_text())['sha256']},indent=2)+'\n')
 print(json.dumps(manifest))
if __name__=='__main__':run()
