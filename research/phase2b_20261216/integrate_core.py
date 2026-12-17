"""Trace real cached source facts through the shared contract, without refetching."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import json,hashlib
import pandas as pd
from research.phase2b_20261216.core.contracts import Observation,eligibility
from research.phase2b_20261216.core.storage import RawStore,CaptureStore
ROOT=Path(__file__).resolve().parents[2];EV=ROOT/'reports/bp_sports_2_0_phase2b/evidence';CACHE=Path('/workspace/bp-phase2b-data')
def load(p):return json.loads(p.read_text())
def run():
    out=CACHE/'core_integration_v3'
    if out.exists():raise FileExistsError('choose a new integration version')
    out.mkdir();store=CaptureStore(out/'observations.sqlite');rawstore=RawStore(out);now=datetime.now(timezone.utc).isoformat();staged=[];receipts=[]
    def add(sport,raw,receipt,records):
        digest=hashlib.sha256(raw).hexdigest();expected=receipt.get('sha256',receipt.get('payload_sha256'));assert digest==expected
        rawstore.put(raw);receipts.append({'sport':sport,'raw_payload_hash':digest,'upstream_acquisition_time':receipt.get('acquired_at',receipt.get('acquired_at_utc')),'local_observed_time':now,'source_url':receipt.get('url',receipt.get('source_url'))})
        for entity,provider,gid,event_time,feature,value in records:
            staged.append(Observation(source_id='phase2b_observer/'+sport,source_url=receipt.get('url',receipt.get('source_url')),canonical_entity_id=entity,provider_entity_id=str(provider),feature_id=feature,feature_value=float(value),event_time=event_time,effective_time=None,publication_time=None,first_observed_time=now,acquisition_time=receipt.get('acquired_at',receipt.get('acquired_at_utc')),revision_time=None,source_version='retrospective provider bytes; observed locally now',data_quality_status='valid' if event_time else 'limited',identity_validation_status='verified',missingness_reason=None if event_time else 'event date only; exact timestamp unavailable',raw_payload_hash=digest,transformation_version='raw_fact_contract_v1',evidence_class='verified_point_in_time',event_id=str(gid),data_kind='past_result',sport=sport).validate())
    nr=load(EV/'nhl/v2/dataset_manifest.json')['sources'][0];raw=Path(nr['raw_path']).read_bytes();n=json.loads(raw)
    add('NHL',raw,nr,[(f"nhl:team:{t['id']}",t['id'],n['id'],n['startTimeUTC'],'raw_final_goals',t['score']) for t in [n['homeTeam'],n['awayTeam']]])
    nm=load(EV/'nba/dataset_manifest.json');rr=nm['source_receipts'][0];raw=Path(rr['local_path']).read_bytes();n=pd.read_parquet(rr['local_path']);n=n[n.season_type.eq(2)&n.minutes.notna()&(n.team_id!=n.opponent_team_id)].head(10)
    add('NBA',raw,rr,[(f'nba:espn:athlete:{int(r.athlete_id)}',int(r.athlete_id),r.game_id,pd.Timestamp(r.game_date_time).tz_convert('UTC').isoformat(),'raw_player_minutes',r.minutes) for r in n.itertuples()])
    rr=load(CACHE/'football/nfl_players2024.receipt.json');raw=Path(rr['local_path']).read_bytes();n=pd.read_csv(rr['local_path']);srr=load(CACHE/'football/nfl_schedule.receipt.json');s=pd.read_csv(srr['local_path']);s=s[s.season.eq(2024)&s.game_type.eq('REG')];n=n[n.position.eq('QB')&n.season_type.eq('REG')].merge(s[['season','week','game_id','gameday','gametime','home_team','away_team']],on=['season','week']);n=n[(n.recent_team==n.home_team)|(n.recent_team==n.away_team)];n=n[n.attempts.notna()].head(10)
    add('NFL',raw,rr,[(f'nfl:gsis:athlete:{r.player_id}',r.player_id,r.game_id,pd.Timestamp(str(r.gameday)+' '+str(r.gametime)).tz_localize('America/New_York').tz_convert('UTC').isoformat(),'raw_pass_attempts',r.attempts) for r in n.itertuples()])
    rr=load(CACHE/'football/cfb_matchups2024.receipt.json');raw=Path(rr['local_path']).read_bytes();n=pd.read_csv(rr['local_path']);n=n[n.home_points.notna()].head(10)
    add('CFB',raw,rr,[(f'cfb:source-team:{int(r.home_team_id)}',int(r.home_team_id),r.game_id,None,'raw_final_team_points',r.home_points) for r in n.itertuples()])
    # A second CFB source supplies genuine aware event clocks; keep the old date-only source separate.
    rr=load(CACHE/'football/cfb_passing2024.receipt.json');raw=Path(rr['local_path']).read_bytes();passing=pd.read_csv(rr['local_path']);sr=load(CACHE/'football/cfb_schedule_aware2024.receipt.json');schedule=pd.read_csv(sr['local_path'],compression='gzip').set_index('game_id');records=[]
    for (gid,tid),part in passing.groupby(['game_id','pos_team_id']):
        if gid not in schedule.index:continue
        g=schedule.loc[gid]
        assert int(tid) in [int(g.home_id),int(g.away_id)]
        records.append((f'cfb:source-team:{int(tid)}',int(tid),gid,pd.Timestamp(g.start_date).tz_convert('UTC').isoformat(),'raw_complete_passes',float(part.Comp.sum())))
        if len(records)==10:break
    add('CFB',raw,rr,records)
    rr=load(EV/'cbb/source_receipts.json')[0];raw=Path(rr['path']).read_bytes();n=json.loads(raw);records=[]
    for e in n.get('events',[]):
        c=e['competitions'][0]
        if not c['status']['type']['completed']:continue
        for t in c['competitors']:
            assert str(t['id'])==str(t['team']['id']);records.append((f"cbb:espn:team:{t['id']}",t['id'],e['id'],e['date'],'raw_final_team_points',float(t['score'])))
        if len(records)>=10:break
    add('CBB',raw,rr,records)
    changes=sum(store.record(o)[1] for o in staged);second=sum(store.record(o)[1] for o in staged)
    historical=sum(eligibility(o,(pd.Timestamp(o.event_time)+pd.Timedelta(days=1)).isoformat() if o.event_time else '2025-01-01T00:00:00Z')[0] for o in staged)
    future=sum(eligibility(o,(pd.Timestamp(now)+pd.Timedelta(minutes=1)).isoformat())[0] for o in staged)
    assert changes==len(staged) and second==0 and historical==0 and future==sum(o.event_time is not None for o in staged)
    summary={'observations':len(staged),'by_sport':{s:sum(o.sport==s for o in staged) for s in ['NFL','CFB','NBA','NHL','CBB']},'all_raw_hashes_verified':True,'first_capture_events':changes,'second_unchanged_capture_events':second,'historical_formal_eligible':historical,'after_actual_observation_known_raw_facts':future,'date_only_records_blocked_for_precise_cutoff':sum(o.event_time is None for o in staged),'interpretation':'raw past-game facts newly witnessed now; current receipt does not prove historical availability. Historical feature tables remain B. No pregame roster/starter or model/prediction claimed. Future acceptance demonstrates knowledge-time gate only, not feature freshness or model readiness.','local_store':str(out),'database_sha256':hashlib.sha256((out/'observations.sqlite').read_bytes()).hexdigest(),'receipts':receipts}
    (EV/'core/actual_contract_integration_v3.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k!='receipts'}))
if __name__=='__main__':run()
