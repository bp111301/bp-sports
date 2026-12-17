"""Append one safe corrected CFB statistic observation; prior failure stays retained."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,collections
from research.phase2d_20261217.observations import ObservationArchive
from .adapters import college_statistics
from .probe import E,DATA

def run():
 out=E/'statistics_recovery_v2.json'
 if out.exists():raise FileExistsError(out)
 r=next(x for x in json.loads((E/'extension_v1.json').read_text())['sources'] if x['source_id']=='cfb_statistics');raw=Path(r['receipt']['path']).read_bytes();records=college_statistics('CFB',json.loads(raw),'127')
 for item in records:item['transformation_version']='phase2d-college-statistics-v2'
 a=ObservationArchive(DATA/'store');before=a.record_poll(raw,records,source_id=r['source_id'],source_url=r['url'],source_schema_version='phase2d-college-statistics-v2');db=DATA/'store/observations.sqlite';h=hashlib.sha256(db.read_bytes()).hexdigest();after=a.record_poll(raw,records,source_id=r['source_id'],source_url=r['url'],source_schema_version='phase2d-college-statistics-v2');assert not after['changed_count'] and h==hashlib.sha256(db.read_bytes()).hexdigest();stored=a.observations()
 result={'at':datetime.now(timezone.utc).isoformat(),'correction':'Source duplicated receiving:receivingYards with exactly equal2249.0 values. V1 safely blocked it; v2 collapses exactly equal duplicate values with explicit count, conflicting duplicates still reject. No network rerun or old observation overwrite.','first_new_observations':before['changed_count'],'identical_duplicates_collapsed':records[0]['feature_value']['identical_duplicate_statistics_collapsed'],'raw_receipt':r['receipt'],'poll_receipt':before['receipt'],'archive_path':str(DATA/'store'),'archive_sqlite_sha256':h,'observation_count':len(stored),'sport_counts':dict(collections.Counter(x['sport'] for x in stored)),'unchanged_replay_changes':after['changed_count'],'unchanged_database_hash':True,'publication_clocks_known':sum(x['publication_time'] is not None for x in stored),'all_raw_hashes_verified':all(hashlib.sha256((DATA/'store/raw'/x['raw_payload_hash'][:2]/x['raw_payload_hash']).read_bytes()).hexdigest()==x['raw_payload_hash'] for x in stored),'storage_bytes':sum(p.stat().st_size for p in DATA.rglob('*') if p.is_file())}
 with out.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps({k:v for k,v in result.items() if k not in ['raw_receipt','poll_receipt']},indent=2))
if __name__=='__main__':run()
