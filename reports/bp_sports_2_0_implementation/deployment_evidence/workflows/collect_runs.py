import json,subprocess
from pathlib import Path
REPO='bp111301/bp-sports'
ids=[49699165539,49700668085,49701808208,49702323010,49704610516,49705885578,49702103256,49702532947,49702532980,49702532957,49702532978,49702532955,49702532943,49702532928,49703017958,49704692619,49704922980,49704923219,49703858411,49704695431,49706395723,49706221139,49706221158,49706232270,49706237211,49707111740,49708528573,49708786664,49708786418,49702654388,49707512212,49708229809]
result=[]
for run_id in ids:
 x=json.loads(subprocess.check_output(['gh','api',f'repos/{REPO}/actions/runs/{run_id}'],text=True))
 item={k:x.get(k) for k in ('id','name','path','event','head_sha','head_branch','status','conclusion','created_at','updated_at','html_url')}
 if run_id in (49706395723,49702654388):
  jobs=json.loads(subprocess.check_output(['gh','api',f'repos/{REPO}/actions/runs/{run_id}/jobs'],text=True))
  item['jobs']=[{k:j.get(k) for k in ('name','conclusion','head_sha','html_url')} for j in jobs['jobs']]
 result.append(item)
Path(__file__).with_name('runs.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'runs':len(result),'non_success':[{'id':r['id'],'conclusion':r['conclusion']} for r in result if r['conclusion']!='success']}))
