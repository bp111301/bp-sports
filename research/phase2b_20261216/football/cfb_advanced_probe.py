"""Small public advanced passing samples plus bounded PBP release discovery."""
from pathlib import Path
import json,requests,importlib.util
s=importlib.util.spec_from_file_location('football_acquire',Path(__file__).with_name('acquire.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
OUT=Path('reports/bp_sports_2_0_phase2b/evidence/football');rows=[]
for key,url in [('cfb_passing2024','https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_cfb_adv_passing/adv_passing_2024.csv'),('cfb_schedule_aware2024','https://github.com/sportsdataverse/sportsdataverse-data/releases/download/cfb_schedules/cfb_schedules_2024.csv.gz')]:rows.append(m.fetch(key,url))
# Inspect one known release metadata endpoint, not repository-wide file scans.
url='https://api.github.com/repos/sportsdataverse/cfb-data/releases/tags/pbp';r=requests.get(url,timeout=25);meta={'url':url,'http_status':r.status_code,'assets':[]}
if r.status_code==200:meta['assets']=[{'name':a['name'],'bytes':a['size'],'url':a['browser_download_url']} for a in r.json().get('assets',[]) if '2024' in a['name']]
meta['decision']='No automatic large PBP acquisition; sample advanced passing and schedule first; examine bounded assets only.'
(OUT/'cfb_advanced_access.json').write_text(json.dumps({'samples':rows,'pbp_release_probe':meta},indent=2)+'\n');print(json.dumps({'samples':[{k:r.get(k) for k in ['source_id','status','bytes']} for r in rows],'pbp':meta},indent=2))
