"""Compact registry/quality evidence from hashed local acquisitions; no training."""
from pathlib import Path
import json,hashlib,collections,math
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];REPORT=ROOT/'reports/bp_sports_2_0_phase2b';EV=REPORT/'evidence';CACHE=Path('/workspace/bp-phase2b-data')
def read(p):return json.loads(Path(p).read_text())
def write(p,d):Path(p).write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
def get(r,*keys):return next((r[k] for k in keys if r.get(k) is not None),'Not established in bounded sample')

def assemble():
    prefix=EV/'nhl/prefix_2024_v1'
    if not (prefix/'coverage.json').exists():raise RuntimeError('Wait for canonical NHL acquisition/coverage; do not publish planned counts')
    out=EV/'consolidated_v3';out.mkdir(exist_ok=False)
    providers=[];access=[]
    for section in ['nhl','nba','football','cbb']:
        entries=read(EV/section/'provider_registry.json')
        if section=='nhl':
            newer=read(prefix/'provider_registry.json');names={get(r,'provider_name','provider') for r in newer};entries=newer+[r for r in entries if get(r,'provider_name','provider') not in names]
        for entry in entries:
            providers.append({'provider_name':get(entry,'provider_name','provider'),'official_url':get(entry,'official_url'),'sports':get(entry,'sports'),'available_features':get(entry,'available_features'),'historical_date_coverage':get(entry,'historical_date_coverage','historical_coverage'),'data_format':get(entry,'data_format','format'),'access_requirements':get(entry,'access_requirements'),'free_or_paid':get(entry,'free_or_paid','free_paid'),'licensing_redistribution':get(entry,'licensing_and_redistribution','licensing_redistribution','license_redistribution'),'rate_limits':get(entry,'rate_limits'),'update_frequency':get(entry,'update_frequency'),'publication_timestamp_availability':get(entry,'publication_timestamp_availability'),'historical_revision_behavior':get(entry,'historical_revision_behavior'),'identity_mapping_requirements':get(entry,'identity_mapping_requirements','identity_mapping'),'reliability':get(entry,'reliability'),'integration_complexity':get(entry,'integration_complexity'),'live_inference_suitability':get(entry,'suitability_live_inference','live_inference_suitability'),'classification':get(entry,'classification'),'evidence':str((EV/section/'provider_registry.json').relative_to(REPORT))})
        for name in ['access_results.json','source_access.json','cfb_advanced_access.json','nfl_injuries_probe.json']:
            f=EV/section/name
            if f.exists():
                raw=read(f)
                if isinstance(raw,dict):raw=[raw]
                access.extend(dict(sport_section=section,**r) for r in raw)
    write(out/'provider_inventory.json',providers);write(out/'source_access_results.json',access)
    pd.DataFrame(providers).to_csv(out/'provider_inventory.csv',index=False)
    n=read(prefix/'coverage.json');b=read(EV/'nba/coverage.json');f=read(EV/'football/cfb_advanced_manifest.json');c=read(EV/'cbb/fullseason_v2_summary.json');q=read(EV/'football/quality_coverage.json');nfl=next(x for x in q if x['sport']=='NFL' and 'missingness' in x)
    comparison=[{'sport':'NHL','original_families':'Elo/goals/rest/special-team rates; compromised reference probabilities','new_families':'attacking-net shot geometry/near-net proxies; PP/PK exposure counts; prior goalie profiles; no xG/GSAx','validated_games':n['validated_games'],'feature_rows':n['team_game_rows'],'seasons':'2024–25 bounded UTCprefix','teams':n['teams'],'historical_point_in_time':'B reconstructed only; publication unavailable','missingness':n['missingness'],'live':'Official event API sampled; announcement receipts absent; no scheduler','readiness':'B event-history development; C starter/freshness capture; D xG licensing/vintage','scope_note':'Prefix from startUTC2024-10-04 to<2025-01-01; old82SEA pilot retained; not net-new matchups vs old9781archive'},
    {'sport':'NBA','original_families':'Team efficiency/Elo/rest plus limited injury adjustment','new_families':'prior player minutes/points/usage histories and mechanical replacement-minute hypothesis; two injury-report payloads','validated_games':sum(x['games'] for x in b),'feature_rows':sum(x['player_game_rows'] for x in b),'seasons':'provider labels2023,2024,2025','teams':30,'historical_point_in_time':'B reconstructed; no historical publication/roster proof','missingness':{'prior_minutes_by_season':{str(x['season']):x['prior_minutes_missing_fraction'] for x in b}},'live':'ESPN boxes/catalog and official injury PDFs sampled; player/status crosswalk unresolved','readiness':'B past player profiles; C injury/lineup/impact calibration','scope_note':'Provider type2 includes1231games in2024/2025; cup/regular-season scope claims not inferred; actual target participants cannot index pregame roster'},
    {'sport':'NFL','original_families':'Frozen V4 EPA/team/QB features; only45observed-feature research games','new_families':'2024 prior QB passing/rushing EPA/counts, prior OL participant continuity and6215archivedinjuryreport rows','validated_games':272,'feature_rows':544,'seasons':'2024REG','teams':32,'historical_point_in_time':'B reconstructed; EPA version/publication unknown','missingness':nfl['missingness'],'live':'nflverse stats and injury archive sampled; no verified historical publication/forecast evidence','readiness':'B prior participant/count diagnostics; C confirmedQB/line injuries/weather forecasts','scope_note':'272historical feature games vs45currentreceipt games is not growth in genuine prospective outcomes'},
    {'sport':'CFB','original_families':'V1 team efficiency/Elo/talent + earlier QB count research','new_families':'aware joined team-QB passing/dropback/completion/sack history; EPA/CPOE only retrospective; guarded source-calendar schedule tables','validated_games':f['feature_games'],'feature_rows':f['feature_rows'],'seasons':'2024','teams':f['team_count'],'historical_point_in_time':'B count reconstruction; 0%publication; EPA/CPOE modelvintage unknown','missingness':{'prior3_counts':1-f['counts_nonmissing'],'prior3_epa':1-f['epa_nonmissing'],'prior3_cpoe':1-f['cpoe_nonmissing']},'live':'Open archives sampled; CFBD401; no verified starter/opt-out feed','readiness':'B team counts/aware schedule; constrained retrospective EPA/CPOE only; C postseason/ownership','scope_note':'2951passerrows allvalid after retaining legitimate sack-only appearances; no guessed playerIDs'},
    {'sport':'CBB','original_families':'Elo/team efficiency/paired roster challenger; neutral-site weakness','new_families':'full prior-day possessions/offensive-defensive efficiency; conservative venue checks; no new longitudinal roster dataset','validated_games':c['games'],'feature_rows':c['team_game_rows'],'seasons':'2024label (2023–24)','teams':c['teams'],'historical_point_in_time':'B reconstructed; no original publication or historical venue affiliation','missingness':{'prior_efficiency':c['prior_efficiency_missingness'],'strict_venue_class_for_500sample':1.},'live':'ESPN event API sampled; full archive cadence not independently guaranteed','readiness':'B unadjusted efficiency; C authoritative venue/roster/opponent adjustment','scope_note':'717provider IDs not717D1teams; 500sample games separate/overlap unknown; no target accuracy evaluated'}]
    write(out/'sport_comparison.json',comparison)
    pd.DataFrame([{**x,'missingness':json.dumps(x['missingness'])} for x in comparison]).to_csv(out/'sport_comparison.csv',index=False)
    families=[]
    for section,name in [('nba','feature_readiness.json'),('football','readiness.json'),('cbb','feature_readiness.json')]:
        for r in read(EV/section/name):families.append({'sport':r.get('sport',section.upper()),'family':get(r,'family','feature_family'),'grade':get(r,'readiness','grade'),'constraints':get(r,'conditions','constraint','reason'),'source':str((EV/section/name).relative_to(REPORT))})
    families[:0]=[{'sport':'NHL','family':'completeprefix prior-game geometry/special-team exposure counts','grade':'B','constraints':'Finite prefix coverage; proper attacking-net coordinates; no historical publication or xG claim','source':'evidence/nhl/prefix_2024_v1/coverage.json'},{'sport':'NHL','family':'goalie ability/workload profiles with unknown/projected/confirmed API','grade':'B','constraints':'Past-game raw goalie facts only; independent pre-cutoff receipt needed to select projected/confirmed, none empirically acquired','source':'NHL_DATA_ACQUISITION.md'},{'sport':'NHL','family':'goalie projections/confirmations, current injury/scratch state','grade':'C','constraints':'Future canonical timestamped announcements; never box-score actualstarter proxy','source':'NHL_DATA_ACQUISITION.md'},{'sport':'NHL','family':'third-party xG/GSAx and hockeyR model/data use','grade':'D','constraints':'MoneyPuck askslicense; independenthockeyR dataset/model licenses/currentvintage unverified, no weights imported','source':'evidence/nhl/hockeyr_probe.json'}]
    families.extend([{'sport':sport,'family':family,'grade':'E','constraints':reason,'source':'LEAKAGE_PREVENTION_REPORT.md'} for sport,family,reason in [
        ('NHL','actual target box goalie as earlier confirmed starter','Explicitly forbidden; future announcement receipts needed'),
        ('NBA','actual target minutes/participants as earlier roster or expected-minute inputs','Future participation may not define a pregame roster'),
        ('NFL','postgame observed weather as an archived pregame forecast','173nonmissing actual temp/wind records have no forecast issuance receipts'),
        ('CFB','final-season aggregates or future-starter labels as earlier feature evidence','Exclude future knowledge; EPA/CPOE version evidence remains unresolved'),
        ('CBB','current arena affiliation as automatic historical true-neutral proof','Dated authoritative arena/event evidence required')]])
    write(out/'feature_readiness.json',families);pd.DataFrame(families).to_csv(out/'feature_readiness.csv',index=False)
    datasets=[('NHL',Path('/workspace/bp-phase2b-data/nhl/prefix_2024_v1/validated_v1/features.csv'),['near_net_share_5','shot_distance_5','pp_attempts_5','pk_attempts_5','rest_days'],'team_id','date'),('NFL',Path('/workspace/bp-phase2b-data/football/features_v4/nfl_pregame.parquet'),['qb_prior3_epa_per_dropback','qb_prior3_completion','qb_prior3_sack_rate','qb_prior3_rush_epa_per_carry','ol_prior_two_game_retention'],'team','event_date'),('CFB',Path(f['path']),['prior3_completion_rate','prior3_sack_rate','prior3_epa_per_dropback','prior3_cpoe'],'team_id','event_time'),('CBB',Path('/workspace/bp-phase2b-data/cbb/fullseason_v2/prior_efficiency.parquet'),['prior_off_eff','prior_def_eff'],'team_id','cutoff')]
    for m in read(EV/'nba/dataset_manifest.json')['artifacts']:datasets.append(('NBA',Path(m['path']),['prior_minutes_mean5','prior_points_mean5','prior_usage_proxy'],'team_id','game_date_time'))
    distributions=[];strata=[];manifests=[];correlations=[]
    for sport,path,cols,teamcol,datecol in datasets:
        d=pd.read_csv(path) if path.suffix=='.csv' else pd.read_parquet(path);manifests.append({'sport':sport,'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'rows':len(d),'layer':'feature','storage':'local outsideGit; redistribution not assumed'})
        for col in cols:
            v=pd.to_numeric(d[col],errors='coerce').dropna();q1=v.quantile(.25) if len(v) else None;q3=v.quantile(.75) if len(v) else None;iqr=q3-q1 if len(v) else None
            distributions.append({'sport':sport,'file':path.name,'feature':col,'rows':len(d),'usable_rows':len(v),'missing_fraction':1-len(v)/len(d),'min':float(v.min()) if len(v) else None,'median':float(v.median()) if len(v) else None,'max':float(v.max()) if len(v) else None,'outlier_fraction_3IQR':float(((v<q1-3*iqr)|(v>q3+3*iqr)).mean()) if len(v) and iqr>0 else None,'outlier_note':'descriptive3IQR flags, no wins/losses inspected or rows removed'})
        if 'season' in d:
            for key,g in d.groupby('season',dropna=False):strata.append({'sport':sport,'dimension':'season','value':str(key),'rows':len(g),'source_file':path.name})
        for key,g in d.groupby(teamcol,dropna=False):strata.append({'sport':sport,'dimension':'team','value':str(key),'rows':len(g),'source_file':path.name,'feature_missing_fraction_mean':float(g[cols].isna().mean().mean())})
        dates=pd.to_datetime(d[datecol],utc=True,errors='coerce')
        for key,g in d.groupby(dates.dt.strftime('%Y-%m'),dropna=False):strata.append({'sport':sport,'dimension':'month','value':str(key),'rows':len(g),'source_file':path.name})
        corr=d[cols].corr(min_periods=10)
        for i,a in enumerate(cols):
            for b in cols[i+1:]:
                value=corr.loc[a,b]
                correlations.append({'sport':sport,'source_file':path.name,'feature_a':a,'feature_b':b,'pearson_input_only':float(value) if pd.notna(value) else None,'interpretation':'development redundancy descriptor, no target/outcome/predictive value test'})
    write(out/'dataset_manifests.json',manifests);write(out/'feature_distributions.json',distributions);write(out/'coverage_strata.json',strata);write(out/'input_redundancy.json',correlations)
    pd.DataFrame(distributions).to_csv(out/'feature_missingness_distributions.csv',index=False);pd.DataFrame(strata).to_csv(out/'coverage_strata.csv',index=False)
    # Bounded source/cached storage measurement, not a paid-storage allocation.
    files=[p for p in CACHE.rglob('*') if p.is_file()];storage={'measured_cache_bytes':sum(p.stat().st_size for p in files),'files':len(files),'cache_root':str(CACHE),'feature_payload_bytes':sum(x['bytes'] for x in manifests),'includes_retained_versions_and_named/contentaddressed_cache_copies':True,'raw_in_git':False,'paid_resources_purchased':False}
    write(out/'storage_measurement.json',storage)
    return comparison,providers,families
if __name__=='__main__':
    c,p,f=assemble();print(json.dumps({'sports':len(c),'provider_evaluations':len(p),'feature_families':len(f)},indent=2))
