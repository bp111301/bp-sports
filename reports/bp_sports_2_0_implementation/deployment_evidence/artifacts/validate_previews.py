import hashlib,json,re
from pathlib import Path
from urllib.request import Request,urlopen
ROOT=Path(__file__).resolve().parents[4]
prefix='https://raw.githubusercontent.com/bp111301/bp-sports/main/data/matchup_previews/'
def remote(path,limit):
 with urlopen(Request(prefix+path,headers={'User-Agent':'BP-Phase1-Verification'}),timeout=25) as r: raw=r.read(limit+1)
 if len(raw)>limit:raise ValueError('Declared response limit exceeded')
 return raw
index_raw=remote('index.json',2*1024*1024);index=json.loads(index_raw)
maximum=0
for key,item in index['games'].items():
 assert re.fullmatch(r'games/[0-9a-f]{64}\.json',item['path'])
 raw=(ROOT/'data/matchup_previews'/item['path']).read_bytes()
 assert len(raw)==item['bytes'] and len(raw)<=256*1024
 assert hashlib.sha256(raw).hexdigest()==item['sha256']
 maximum=max(maximum,len(raw))
samples=[]
for sport in ('NFL','CFB','NHL','NBA','CBB'):
 key=next(k for k in index['games'] if k.startswith(sport+':'))
 item=index['games'][key];raw=remote(item['path'],256*1024)
 assert len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==item['sha256']
 value=json.loads(raw)
 assert str(value.get('game_id'))==key.split(':',1)[1]
 samples.append({'key':key,'bytes':len(raw),'sha256':item['sha256'],'remote_verified':True})
result={'remote_index_bytes':len(index_raw),'index_limit':2*1024*1024,'games':len(index['games']),
 'max_game_bytes':maximum,'game_limit':256*1024,'all_local_published_hashes_valid':True,
 'generated_at_utc':index['generated_at_utc'],'errors':index.get('errors'),'remote_samples':samples}
Path(__file__).with_name('validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
