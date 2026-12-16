"""Standalone research curves from retained diagnostic buckets; no refitting."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'reports/bp_sports_2_0_phase2/figures';OUT.mkdir(exist_ok=True)
E=ROOT/'reports/bp_sports_2_0_phase2/evidence/calibration/run_20261216_v2'
rows=json.loads((E/'confidence_buckets_with_intervals.json').read_text());results=json.loads((E/'calibration_results.json').read_text())
fig,axes=plt.subplots(2,3,figsize=(13,8),sharex=True,sharey=True)
for ax,sport in zip(axes.flat,['NFL','CFB','NBA','NHL','CBB']):
    selected=next(r['method'] for r in results if r['sport']==sport and r['selected_on_validation'])
    for method,color in [('raw','#3b78c8')]+([] if selected=='raw' else [(selected,'#cf5d25')]):
        bucket=[r for r in rows if r['sport']==sport and r['method']==method and r['n']]
        x=[r['mean_confidence'] for r in bucket];y=[r['accuracy'] for r in bucket]
        err=[[r['accuracy']-r['binomial_wilson_95ci'][0] for r in bucket],[r['binomial_wilson_95ci'][1]-r['accuracy'] for r in bucket]]
        ax.errorbar(x,y,yerr=err,fmt='o-',capsize=3,color=color,label=method,alpha=.85)
        for xx,yy,r in zip(x,y,bucket):ax.annotate(str(r['n']),(xx,yy),xytext=(4,4),textcoords='offset points',fontsize=7)
    ax.plot([.5,1],[.5,1],'--',color='gray',lw=1);ax.set_title(sport);ax.grid(alpha=.2);ax.legend(fontsize=8);ax.set_xlim(.48,1.02);ax.set_ylim(-.03,1.03)
axes.flat[5].axis('off');axes.flat[5].text(0,.8,'Previously exposed historical diagnostics\nNumbers label bucket sample sizes.\nBars: per-bucket Wilson 95% intervals.\nThese ignore repeated-team/date dependence.\nSelection used earlier validation only.\nNo candidate is qualified.',fontsize=11,va='top',linespacing=1.8)
fig.supxlabel('Mean predicted winner confidence');fig.supylabel('Observed winner accuracy');fig.suptitle('Phase 2 calibration diagnostics — no untouched prospective holdout',fontsize=14);fig.tight_layout(rect=(.02,.02,1,.95))
for ext in ['png','svg']:fig.savefig(OUT/f'calibration_diagnostics.{ext}',dpi=170)
(OUT/'plot_environment.json').write_text(json.dumps({'matplotlib':matplotlib.__version__,'source':'retained buckets; no models fit by plot tool'},indent=2)+'\n')
