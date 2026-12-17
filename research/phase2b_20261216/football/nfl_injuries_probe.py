"""Bounded official nflverse release metadata and <=5MB historical sample."""
from pathlib import Path
from datetime import datetime,timezone
import requests,json,hashlib,io,pandas as pd
CACHE=Path('/workspace/bp-phase2b-data/football');OUT=Path('reports/bp_sports_2_0_phase2b/evidence/football/nfl_injuries_probe.json')
def run():
 if OUT.exists():raise SystemExit('Probe exists; inspect receipt instead of refetch')
 url='https://api.github.com/repos/nflverse/nflverse-data/releases/tags/injuries';now=datetime.now(timezone.utc).isoformat();r=requests.get(url,timeout=25);result={'metadata_url':url,'acquired_at':now,'first_observed_at':now,'publication_time':None,'http_status':r.status_code,'assets':[],'model_training':False,'classification':'research-only retrospective; source clock not historical publication proof'}
 if r.status_code==200:
  assets=[x for x in r.json().get('assets',[]) if x['name'] in ['injuries_2024.csv','injuries_2024.parquet']];result['assets']=[{k:a[k] for k in ['name','size','browser_download_url','created_at','updated_at']} for a in assets];asset=next((x for x in assets if x['name'].endswith('.csv') and x['size']<=5000000),None)
  if asset:
   response=requests.get(asset['browser_download_url'],stream=True,timeout=30);result['sample_http_status']=response.status_code
   if response.status_code==200:
    chunks=[];n=0
    for chunk in response.iter_content(65536):
     n+=len(chunk)
     if n>5000000:raise ValueError('sample byte ceiling')
     chunks.append(chunk)
    raw=b''.join(chunks);sha=hashlib.sha256(raw).hexdigest();p=CACHE/(sha+'.csv');
    if not p.exists():p.write_bytes(raw)
    d=pd.read_csv(io.BytesIO(raw));result.update(rows=len(d),columns=list(d),bytes=len(raw),sha256=sha,local_path=str(p),null_fraction={c:float(d[c].isna().mean()) for c in d},gsis_id_coverage=float(d.gsis_id.notna().mean()) if 'gsis_id'in d else None,sample_date_fields={c:d[c].dropna().astype(str).head(3).tolist() for c in d if any(k in c.lower() for k in ['date','time','modified'])},status_counts={c:{str(k):int(v) for k,v in d[c].value_counts(dropna=False).items()} for c in d if 'status'in c})
    result['decision']='Sample acquired; injury report/status and stable IDs support limited historical data research only. Provider date_modified/releasecreated/updated are NOT independentlyverified publication clocks. No pregameavailabilityprobabilities fitted.'
   else:result['decision']='Sample unavailable; stopped without bypass or retry'
  else:result['decision']='No2024CSVasset within5MB ceiling; stopped aftermetadata'
 else:result['decision']='Publicmetadata unavailable; stopped withoutbypass'
 OUT.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['columns','null_fraction','status_counts']},indent=2))
if __name__=='__main__':run()
