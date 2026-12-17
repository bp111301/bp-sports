"""Bounded explicit official PDF samples; filename labels are not publication clocks."""
from pathlib import Path
from datetime import datetime,timezone
import json,subprocess
from research.phase2b_20261216.core.acquisition import Fetcher
from .probe import E,DATA

def run():
 out=E/'nba_documents_v1.json'
 if out.exists():raise FileExistsError(out)
 f=Fetcher(DATA/'http');rows=[]
 # Established official endpoint pattern from Phase2B; these are two explicit samples,
 # not a claim that an unavailable redirecting index has been scraped successfully.
 for label in ['12_00AM','12_30AM']:
  url='https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-17_'+label+'.pdf';row={'source_id':'nba_official_document_'+label,'sport':'NBA','url':url,'policy':'bounded official PDF source family previously accepted; document-only until player IDs independently mapped'}
  try:
   r=f.fetch(url,row['source_id'],access_allowed=True,max_bytes=1000000,min_interval=1,timeout=12);p=Path(r['path']);target=DATA/('nba_'+label+'.txt');subprocess.run(['pdftotext','-layout',str(p),str(target)],check=True,timeout=10);row.update(status='acquired',receipt=r,text_path=str(target))
  except Exception as ex:row.update(status='blocked',reason=str(ex),error=type(ex).__name__)
  rows.append(row)
 with out.open('x') as h:json.dump({'observed_at':datetime.now(timezone.utc).isoformat(),'samples':rows,'index_status':'2025-26 redirects to2026-27 thenwww.nba.com/players/injury-report; no automatic cross-host follow performed'},h,indent=2);h.write('\n')
 print(json.dumps([{k:r.get(k) for k in ['source_id','status','reason']} for r in rows],indent=2))
if __name__=='__main__':run()
