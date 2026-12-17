"""Reviewed same-host NBA index recovery plus bounded college source samples."""
from pathlib import Path
from datetime import datetime,timezone
import json,re,subprocess
from research.phase2b_20261216.core.acquisition import Fetcher
from .probe import DATA,E
JOBS=[('nba_official_index_current','NBA','https://official.nba.com/nba-injury-report-2026-27-season/'),('cfb_team','CFB','https://site.api.espn.com/apis/site/v2/sports/football/college-football/teams/127'),('cbb_team','CBB','https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/teams/127'),('cfb_statistics','CFB','https://site.api.espn.com/apis/site/v2/sports/football/college-football/teams/127/statistics'),('cbb_statistics','CBB','https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/teams/127/statistics')]
def run():
 out=E/'extension_v1.json'
 if out.exists():raise FileExistsError(out)
 f=Fetcher(DATA/'http');rows=[]
 for sid,sport,url in JOBS:
  item={'source_id':sid,'sport':sport,'url':url,'access_basis':'reviewed exact same official NBA host redirect target, or public inherited ESPN source family; bounded research only'}
  try:
   receipt=f.fetch(url,sid,access_allowed=True,max_bytes=2000000,min_interval=1,timeout=15);raw=Path(receipt['path']).read_bytes();item.update(status='acquired',receipt=receipt)
   if sid=='nba_official_index_current':
    links=sorted(set(re.findall(r'https://ak-static\.cms\.nba\.com/referee/injury/[^"\s<>]+\.pdf',raw.decode(errors='replace'))));item['pdf_links']=links
    if links:
     # Only the latest listed actual link; URL's report label is not publication proof.
     url2=links[-1];r2=f.fetch(url2,'nba_official_pdf',access_allowed=True,max_bytes=2000000,min_interval=1,timeout=15);item['pdf_receipt']=r2
     pdf=Path(r2['path']);text=DATA/'nba_latest_pdf_text.txt';subprocess.run(['pdftotext','-layout',str(pdf),str(text)],check=True);item['pdf_extracted_text_path']=str(text)
   else:item['top_keys']=list(json.loads(raw))[:15]
  except Exception as ex:item.update(status='blocked',error=type(ex).__name__,reason=str(ex))
  rows.append(item)
 with out.open('x') as h:json.dump({'observed_at':datetime.now(timezone.utc).isoformat(),'sources':rows,'redirect_review':'Initial2025-26 index301 pointed to same official host2026-27 route; exact new route reviewed, no arbitrary redirectallowlist.'},h,indent=2);h.write('\n')
 print(json.dumps([{k:r.get(k) for k in ['source_id','status','reason','top_keys']} for r in rows],indent=2))
if __name__=='__main__':run()
