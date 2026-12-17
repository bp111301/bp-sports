"""Standalone reliability curves from saved development predictions, no refitting."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import log_loss
R=Path(__file__).resolve().parents[2];P=R/'reports/bp_sports_2_0_phase2c';E=P/'evidence'
def run():
 out=P/'figures';out.mkdir(exist_ok=False)
 sources=[('NHL',E/'nhl/v4/team_predictions.csv','shot_quality','shot_quality_platt','rating_control','rating_control_platt'),('NBA',E/'nba/predictions_v3.csv','p_raw','p_calibrated',None,None),('NFL',E/'football/run_v2/nfl_predictions.csv','qb_counts_raw','qb_counts_calibrated','control_raw','control_calibrated'),('CFB',E/'football/run_v2/cfb_predictions.csv','qb_counts_raw','qb_counts_calibrated','control_raw','control_calibrated'),('CBB',E/'cbb/v2/evaluation_predictions.csv','opponent_adjusted','opponent_adjusted_calibrated','elo','elo_calibrated')]
 fig,axes=plt.subplots(2,3,figsize=(13,8));bins=[];summary=[]
 for ax,(sport,path,raw,cal,br,bc) in zip(axes.flat,sources):
  d=pd.read_csv(path)
  if sport=='NHL':d=d[d.split.eq('evaluation')]
  if sport=='NBA':
   b=d[d.model.eq('NBA-A')].copy();d=d[d.model.eq('NBA-B')].copy()
   d=d.merge(b[['game_id','p_raw','p_calibrated']],on='game_id',suffixes=('','_control'),validate='one_to_one');br='p_raw_control';bc='p_calibrated_control'
  ax.plot([0,1],[0,1],':',color='gray',linewidth=1)
  for name,col,color,style in [('Candidate raw',raw,'#1976d2','-'),('Candidate calibrated',cal,'#e69f00','-'),('Control raw',br,'#1976d2','--'),('Control calibrated',bc,'#e69f00','--')]:
   y=d.y.to_numpy();p=d[col].to_numpy();summary.append({'sport':sport,'series':name,'n':len(y),'accuracy':float(((p>=.5)==y).mean()),'brier':float(((p-y)**2).mean()),'log_loss':float(log_loss(y,p,labels=[0,1]))})
   xx=[];yy=[]
   for lo in np.arange(0,1,.1):
    keep=(p>=lo)&(p<lo+.1 if lo<.89 else p<=1);n=int(keep.sum())
    if n==0:continue
    x=float(p[keep].mean());v=float(y[keep].mean());xx.append(x);yy.append(v);bins.append({'sport':sport,'series':name,'lower':float(lo),'n':n,'mean_p':x,'observed_home_win_rate':v})
   ax.plot(xx,yy,style,color=color,marker='o',markersize=3,label=name,alpha=.85)
  ax.set(title=f'{sport} · N={len(d):,}',xlim=(0,1),ylim=(0,1),xlabel='Predicted home-win probability',ylabel='Observed home-win fraction');ax.grid(alpha=.15)
 axes.flat[-1].axis('off');handles,labels=axes.flat[0].get_legend_handles_labels();axes.flat[-1].legend(handles,labels,loc='upper left',frameon=False)
 axes.flat[-1].text(0,.55,'Chronological development only.\nNBA pools two evaluation seasons.\nTen probability bins; counts in JSON.\nSmall bins are noisy.\nNo independent qualification.',va='top',fontsize=11)
 fig.suptitle('Phase 2C probability reliability — saved predictions',fontsize=15);fig.tight_layout(rect=(0,0,1,.96));fig.savefig(out/'reliability.png',dpi=160);fig.savefig(out/'reliability.pdf');plt.close(fig)
 for name,obj in [('reliability_bins_v1.json',bins),('raw_calibrated_summary_v1.json',summary)]:
  with (E/'consolidated_v1'/name).open('x') as f:json.dump(obj,f,indent=2,allow_nan=False);f.write('\n')
 print('Saved five-sport reliability PNG/PDF and exact bin/sample evidence')
if __name__=='__main__':run()
