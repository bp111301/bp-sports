"""Inactive NHL prospective protocol and transparent sample planning; no fitting."""
from pathlib import Path
from statistics import NormalDist
import hashlib,json,math
ROOT=Path(__file__).resolve().parents[2]
CANDIDATE='reports/bp_sports_2_0_phase2c/evidence/nhl/v4/shot_quality_bundle.json'
EXPECTED='e8fd0f2917e8c962179c22f393fcac928968f35d7660c8206f246232024b453d'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def validate_protocol(p):
    if p['enabled'] or p['owner_approval'] is not None or p['evaluation_start_at'] is not None:raise ValueError('implementation protocol must remain inactive')
    if p['candidate']['sha256']!=EXPECTED or sha(ROOT/p['candidate']['path'])!=EXPECTED:raise ValueError('frozen candidate mismatch')
    for artifact in p.get('artifacts',[]):
        if sha(ROOT/artifact['path'])!=artifact['sha256']:raise ValueError('protocol artifact changed')
    if p.get('compatibility_manifest') and sha(ROOT/p['compatibility_manifest']['path'])!=p['compatibility_manifest']['sha256']:raise ValueError('compatibility envelope changed')
    if p['calibration_policy']!='raw_only':raise ValueError('failed Phase2C calibrator must not be activated')
    if p['primary_metric']!='paired_brier_difference':raise ValueError('primary endpoint must be declared')
    if p['sample_plan']['minimum_matched_games']<p['sample_plan']['proper_score_n_at_2x_design']:raise ValueError('sample floor below planning criterion')
    if p['primary_control']['same_cutoff_required'] is not True:raise ValueError('unmatched controls forbidden')
    if p['minimum_eligible_coverage']<.95:raise ValueError('coverage threshold weakened')
    return True

def make_protocol():
    import numpy as np
    import pandas as pd
    path=ROOT/'reports/bp_sports_2_0_phase2c/evidence/nhl/v4/team_predictions.csv'
    d=pd.read_csv(path);d=d[d.split.eq('evaluation')];y=d.y.to_numpy();a=d.shot_quality.to_numpy();b=d.rating_control.to_numpy()
    delta=(a-y)**2-(b-y)**2;sd=float(np.std(delta,ddof=1));q=float(np.mean((a>=.5)!=(b>=.5)))
    # A planning sensitivity based on EXPOSED development, never independent evidence.
    alpha=.05;power=.8;z=NormalDist().inv_cdf(1-alpha/2)+NormalDist().inv_cdf(power);effect=.002
    n_score=math.ceil(z*z*sd*sd/(effect*effect)*2)
    def accuracy_n(gain):return math.ceil(z*z*(q-gain*gain)/(gain*gain)*2) if gain<=q else None
    n_accuracy=accuracy_n(.02)
    artifacts=[]
    for rel in [CANDIDATE,'reports/bp_sports_2_0_phase2c/evidence/nhl/v4/rating_control_bundle.json','reports/bp_sports_2_0_phase2c/evidence/nhl/v4/shot_logistic_weights.json','research/phase2c_20261217/nhl_research.py','research/phase2c_20261217/nhl_protocol_v3.json']:
        artifacts.append({'path':rel,'sha256':sha(ROOT/rel)})
    minimum=max(n_score,n_accuracy)
    p={'schema':'phase2d-nhl-protocol-v1','enabled':False,'owner_approval':None,'evaluation_start_at':None,'cohort_id':'nhl-shot-quality-independent-v1-UNSTARTED','candidate':{'id':'nhl-phase2c-v4-shot_quality','path':CANDIDATE,'sha256':EXPECTED},'artifacts':artifacts,'calibration_policy':'raw_only','primary_metric':'paired_brier_difference','primary_control':{'id':'nhl-phase2c-v4-rating_control','same_cutoff_required':True,'maximum_creation_difference_seconds':300,'missing_control_policy':'exclude from conditional paired metric, retain in eligible coverage and missing-control count'},'additional_comparators':['predeclared training-only constant home probability','existing frozen NHL reference only when actual ordered IDs and comparable cutoff available'],'eligible_scope':'official NHL regular-season games with exact canonical ordered team IDs after approved start; all scheduled scope games count in coverage','feature_contract':'frozen Phase2C calendar/previous-UTC-day embargo, ordering, units, raw shot estimator, normalization; actual source knowledge must precede forecast creation/cutoff','initial_policy':'first eligible immutable original between 24 hours and 60 minutes before earliest independently known start','closing_policy':'last valid append-only pregame revision no later than start minus60minutes; primary endpoint uses closing; initial reported separately','revision_policy':'changes append parent hash; stop at earliest actual/known start; opponent changes block until new validated identity; post-start schedule changes never reopen cutoff','missingness_policy':'only explicitly validated fallback; critical unknown/stale/invalid or incomplete history records blocked reason; no arbitrary values or confidence caps','minimum_eligible_coverage':.95,'minimum_capture_success':.99,'sample_plan':{'basis':'exposed 174-game development variance for planning only; not prospective outcomes','source_path':str(path.relative_to(ROOT)),'source_sha256':sha(path),'development_n':len(y),'paired_brier_delta_sd':sd,'winner_discordance':q,'assumed_true_brier_improvement':effect,'alpha':alpha,'power':power,'design_effect_sensitivity':2,'proper_score_n_at_2x_design':n_score,'accuracy_2pp_n_at_2x_design':n_accuracy,'minimum_matched_games':minimum,'reassessment':'An approved nonselection operational pilot may estimate dependence; freeze any revised N and protocol version before opening independent evaluation, never resize from efficacy peeks','calendar_guarantee':None},'secondary_metrics':['log_loss','winner_accuracy','calibration_error','confidence_buckets','initial_vs_closing','coverage','missingness','source_failure'],'uncertainty':'paired UTC-week block bootstrap with season stratification; team/date dependence sensitivity; report few-cluster limitation','interim_reporting':'daily/weekly operational and clearly preliminary descriptive summaries; no efficacy stopping or retuning','final_stopping_rule':'one fixed final analysis after minimum matched N and every included game is final; no positive-efficacy early stop','success_criteria':{'primary':'paired Brier difference estimate <= -0.002 and 95% upper bound <0','accuracy_noninferiority':'paired accuracy lower95%bound >= -0.02','probability_safety':'no unacceptable log-loss/calibration deterioration under predeclared review','coverage':'>=95% of eligible scope, blocks visible; investigate time/venue/source strata'},'failure_criteria':['identity/leakage/post-start edit: immediate quarantine','critical source outage: block predictions, retain failures; no efficacy inference','final proper-score or coverage criteria fail: no promotion'],'production_promotion':'never automatic; requires independent evidence, preservation, owner approval and safe rollback; not authorized inPhase2D','independent_results':None}
    validate_protocol(p);return p

def make_compat_protocol():
    p=make_protocol()
    path='reports/bp_sports_2_0_phase2d/evidence/nhl/adapter_manifest_v1.json'
    manifest=json.loads((ROOT/path).read_text())
    p['schema']='phase2d-nhl-protocol-v2-compatibility-envelope'
    p['supersedes']='protocol_v1 remains preserved for original strict validator, currently blocked'
    p['candidate']['id']=manifest['version']
    p['compatibility_manifest']={'path':path,'sha256':sha(ROOT/path)}
    p['primary_control']['adapter_version']=manifest['version']
    for rel in [manifest['adapter_path'],manifest['guard_path'],'reports/bp_sports_2_0_phase2d/evidence/nhl/current_identity_v1.json']:
        p['artifacts'].append({'path':rel,'sha256':sha(ROOT/rel)})
    p['compatibility_policy']='Exact authoritative current provider IDs, no59to68alias/history transfer, no model/normalization/feature-order change. Separately versioned serving envelope; raw weights remain frozen.'
    p['season_scope_gate']='Current adapter validates20262027 identities only. Qualification sample exceeds one season; additional seasons require a predeclared reviewed compatibility policy before activation or new separately declared cohorts. No silent rollover or pooled changed-model results.'
    p['preactivation_blockers']=json.loads((ROOT/'reports/bp_sports_2_0_phase2d/evidence/nhl/readiness_v3.json').read_text())['gate_B_current_gaps']
    validate_protocol(p)
    return p

def main():
    p=make_protocol();out=ROOT/'reports/bp_sports_2_0_phase2d/evidence/evaluation/protocol_v1.json';out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x') as f:json.dump(p,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps(p['sample_plan'],indent=2))
if __name__=='__main__':main()
