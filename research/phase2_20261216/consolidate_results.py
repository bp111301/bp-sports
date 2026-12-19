from pathlib import Path
import json,csv
R=Path(__file__).resolve().parents[2];P=R/'reports/bp_sports_2_0_phase2';E=P/'evidence';OUT=E/'consolidated_v1';OUT.mkdir(exist_ok=False)
def load(p):return json.loads(p.read_text())
updated={r['sport']:r for r in load(E/'updated_baselines_v2/primary.json')};fb=load(E/'football/summary.json');bb=load(R/'research/phase2_20261216/basketball/run_v2/results.json');nh=load(R/'research/phase2_20261216/nhl/results/v3/results.json')
rows=[]
for sport,choice in [('NFL','full'),('CFB',fb['CFB']['selected']),('NHL',nh['selected']),('NBA','logistic_elo'),('CBB','hist_boost')]:
 if sport in ['NFL','CFB']:
  m=fb[sport]['models'][choice];base=fb[sport]['models']['frozen' if sport=='NFL' else 'archived_control'];ci=m['paired']['accuracy_delta_ci95'];artifact='research/phase2_20261216/football/runs/football-v3-20261216';coverage='14/14 diagnostic;45/142 current graded games have receipt features' if sport=='NFL' else '1536/1536 matched cached diagnostic; full source-vintage coverage unverified';baseline='FrozenV4 same receipt capture' if sport=='NFL' else 'Archived frozen-equivalent OOF control';identifier=f'20261216/football-v3/{sport}/{choice}'
 elif sport=='NHL':
  m=nh['diagnostic']['selected'];base=nh['diagnostic']['logistic_control'];arr=nh['diagnostic']['paired']['date_block_bootstrap_95'];ci=[arr[0][0],arr[1][0]];artifact='research/phase2_20261216/nhl/results/v3';coverage='1312/1312 cached diagnostic; historical publication receipts unverified';baseline='New simple logistic research control; frozen same-cohort unavailable';identifier='NHL_P2_20261216_V1/run-v3/'+choice
 else:
  m=next(x for x in bb['comparisons'] if x['sport']==sport and x['model']==choice);base=next(x for x in bb['comparisons'] if x['sport']==sport and x['model']=='frozen');ci=next(x['accuracy_delta_ci95'] for x in bb['uncertainty'] if x['sport']==sport);artifact='research/phase2_20261216/basketball/run_v2';c=bb['coverage'][sport];coverage=f"{m['n']}/{m['n']} diagnostic; {c['accepted']}/{c['source_denominator']} source rows including pending";baseline='Archived frozen same captured feature cohort';identifier=f'{sport}_P2_CAPTURED_20261216_V1/run-v2/'+choice
 rows.append({'sport':sport,'current_frozen_model':updated[sport]['model'],'original_prospective_accuracy':updated[sport]['original_audit_accuracy'],'updated_prospective_accuracy':updated[sport]['accuracy'],'updated_prospective_n':updated[sport]['graded'],'challenger_identifier':identifier,'candidate_family':choice,'comparable_baseline_backtest_accuracy':base['accuracy'],'baseline_classification':baseline,'challenger_untouched_holdout_accuracy':None,'reused_diagnostic_accuracy':m['accuracy'],'paired_accuracy_improvement':m['accuracy']-base['accuracy'],'challenger_brier':m['brier'],'baseline_brier':base['brier'],'challenger_log_loss':m['log_loss'],'baseline_log_loss':base['log_loss'],'sample_size':m['n'],'coverage':coverage,'accuracy_delta_ci95':ci,'qualification_status':'NOT QUALIFIED; exposed diagnostic and insufficient stable improvement','artifact_path':artifact,'evidence_class':'retrospective reused diagnostic; no new prospective candidate result'})
(OUT/'model_comparison.json').write_text(json.dumps(rows,indent=2)+'\n')
with (OUT/'model_comparison.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(OUT/'paired_evaluation.json').write_text(json.dumps([{k:r[k] for k in ['sport','challenger_identifier','baseline_classification','paired_accuracy_improvement','accuracy_delta_ci95','sample_size','challenger_brier','baseline_brier','challenger_log_loss','baseline_log_loss','coverage']} for r in rows],indent=2)+'\n')
header='| Sport | Frozen / original prospective | Challenger | Matched baseline diagnostic | New untouched holdout | Reused diagnostic | Paired gain | Brier | Log loss | N | Coverage | Accuracy gain 95% CI | Qualification |\n| --- | --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |\n'
for r in rows:
 ci=r['accuracy_delta_ci95'];header+=f"| {r['sport']} | {r['current_frozen_model']} / {r['original_prospective_accuracy']:.2%} | {r['candidate_family']} | {r['comparable_baseline_backtest_accuracy']:.2%} | unavailable; future unopened | {r['reused_diagnostic_accuracy']:.2%} | {r['paired_accuracy_improvement']*100:+.2f}pp | {r['challenger_brier']:.4f} | {r['challenger_log_loss']:.4f} | {r['sample_size']} | conditional matched cohort | [{ci[0]*100:+.2f}, {ci[1]*100:+.2f}]pp | not qualified |\n"
(P/'BASELINE_COMPARISON.md').write_text('''# Baseline comparison

## Original and updated prospective records

Original Dec14 audit snapshot is retained byte-referenced in evidence/original_audit_baselines.json. Updated metrics use six pinned branch snapshots, the snapshot clock, original first-saved forecast policy and confirmed saved outcomes. The legacy audit normalization is reused for comparability, including its explicit unknown-start/identity limitations; it is not a trustworthy-input waiver for training. Primary records may include previously saved disputed results, which are not rewritten or silently cleaned away. Updated evidence is under evidence/updated_baselines_v2. Version1 used an earlier fixed cutoff and is retained as superseded, not canonical.

| Sport | Original W–L / accuracy | Updated W–L / accuracy | Updated Brier | Updated log loss |
| --- | --- | --- | ---: | ---: |
'''+''.join(f"| {r['sport']} | {r['original_audit_wins']}–{r['original_audit_losses']} / {r['original_audit_accuracy']:.2%} | {r['wins']}–{r['losses']} / {r['accuracy']:.2%} | {r['brier']:.4f} | {r['log_loss']:.4f} |\n" for r in updated.values())+'''
These changes reflect additional graded games and cohort mix, not a model update or causal performance gain. NBA displayed primary mixes legacy/team/injury selections; NHL is experimental; CBB is a candidate record.

## New model comparisons

'''+header+'''
All probability metrics in this table are on reused diagnostics. Nothing in the untouched-holdout column is filled from previously seen labels. NHL's matched comparator is a newly fit simple logistic, not its frozen production model; frozen same-cohort probabilities were unavailable. CFB archived control is frozen-equivalent historical OOF, not the current prospective cohort. NFL's full logistic is a failed representative attempt, not a qualifying winner. The comparison JSON records full unique IDs, exact baseline proper scores, coverage denominators and paths.

Always-home, 50/50 proper-score, rating/Elo and logistic baselines are retained in each sport's complete results. Exact50/50 ties may mechanically choose home; that deterministic selection accuracy is not coin-toss skill. Contemporary market odds unavailable; no later closing line substituted. Existing challengers compared on the same saved game cohorts where possible, with timestamp differences disclosed.

Coverage: NFL only45/142 current graded games have eligible receipt features (14 reserved diagnostic); CFB1536/1536 on supplied historical diagnostic, with no verified full publication-vintage denominator; NHL1312/1312 cached diagnostic, not all historical schedule/source coverage. NBA368/381 and CBB1890/1938 accepted source rows include pending exclusions; diagnostic coverage49/49 and224/224. None of these imply complete live supported-game coverage.
''')
print(json.dumps([{k:r[k] for k in ['sport','candidate_family','reused_diagnostic_accuracy','sample_size']} for r in rows]))
