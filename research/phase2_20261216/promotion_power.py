"""Design-only paired power from pinned prospective comparisons; no model tuning."""
from pathlib import Path
import json, math
import numpy as np
import pandas as pd
from scipy.stats import norm
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'reports/bp_sports_2_0_phase2/evidence/promotion_power_v2'
PAIRS={'NFL':('NFL V4 first','NFL final saved ledger'),'CFB':('CFB V1 first','CFB Candidate B'),'NBA':('NBA paired control','NBA availability'),'NHL':('NHL goalie team_control','NHL goalie confirmed_goalie'),'CBB':('CBB paired control','CBB paired challenger')}

def design(n,discordance,target=.02,alpha=.01,power=.8):
    if n<20:return {'status':'insufficient variance sample'}
    if target>discordance:return {'status':'infeasible at observed discordance; assumed improvement exceeds all changed winners','target_absolute_accuracy_gain':target,'observed_discordance':discordance}
    # Normal-approximation design, NOT a confidence bound or promise of power.
    games=math.ceil((norm.ppf(1-alpha/2)+norm.ppf(power))**2*max(discordance-target**2,.001)/(target**2))
    return {'status':'planning estimate only','target_absolute_accuracy_gain':target,'familywise_alpha':.05,'per_sport_alpha':alpha,'power':power,'iid_paired_games':games,'conservative_cluster_sensitivity_2x_games':2*games}

def run():
    OUT.mkdir(exist_ok=False)
    d=pd.read_csv(ROOT/'reports/bp_sports_2_0_phase2/evidence/updated_baselines_v2/normalized_forecasts.csv',dtype={'game_id':str,'home':str,'away':str})
    rows=[]
    for sport,(a,b) in PAIRS.items():
        def cohort(m):
            z=d[(d.model==m)&(d.scored==True)].copy()
            return z.drop_duplicates('game_id')
        g=cohort(a).merge(cohort(b),on='game_id',suffixes=('_a','_b'),validate='one_to_one')
        good=(g.home_a==g.home_b)&(g.away_a==g.away_b)&(g.y_a==g.y_b)
        excluded=g.loc[~good,'game_id'].tolist();g=g[good]
        ca=(g.p_a>=.5)==g.y_a;cb=(g.p_b>=.5)==g.y_b;q=float((ca!=cb).mean()) if len(g) else 0
        dates=pd.to_datetime(g.start_a,utc=True,format='mixed').dt.date;n_days=dates.nunique()
        # Frequency is descriptive current live ledger, not guaranteed future schedules.
        observed_days=(max(dates)-min(dates)).days+1 if len(g) else 0
        rate=len(g)/observed_days if observed_days else 0
        r={'sport':sport,'control':a,'comparison':b,'paired_n':len(g),'date_clusters':int(n_days),'discordance_rate':q,'descriptive_accuracy_delta':float(cb.mean()-ca.mean()),'excluded_identity_or_label_ids':excluded,'observed_paired_games_per_calendar_day':rate,'designs':[design(len(g),q,t) for t in (.02,.03,.05)],'candidate_discordance_sensitivity':[dict(assumed_discordance=qq,**design(max(len(g),20),qq,.02)) for qq in (.10,.25)],'limitations':['Observed discordance comes from existing different policies; new candidates may differ','Normal approximation; serial/team/date dependence not fully known','2x is a sensitivity scenario, not an estimated or guaranteed design effect','Calendar duration must be recomputed using future supported matched coverage; full season required across regimes','Unequal policy capture times do not establish causal feature benefit']}
        for plan in r['designs']+r['candidate_discordance_sensitivity']:
            if plan['status']=='planning estimate only':plan['calendar_days_at_observed_rate_2x_sensitivity']=math.ceil(plan['conservative_cluster_sensitivity_2x_games']/rate) if rate else None
        rows.append(r)
    (OUT/'planning.json').write_text(json.dumps(rows,indent=2)+'\n')
    pd.DataFrame([{k:v for k,v in r.items() if not isinstance(v,(list,dict))} for r in rows]).to_csv(OUT/'paired_variance.csv',index=False)
    print(json.dumps([{k:r[k] for k in ['sport','paired_n','discordance_rate','designs']} for r in rows],indent=2))
if __name__=='__main__':run()
