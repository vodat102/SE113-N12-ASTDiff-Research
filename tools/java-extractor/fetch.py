"""Optional reproducibility step. Fetch only the exact data files, without executing them."""
from pathlib import Path
import json,hashlib,urllib.request,concurrent.futures,time,re
base=Path(__file__).resolve().parent
def fetch(arg):
 r,side=arg
 folder=base/'local'/r['id']
 folder.mkdir(exist_ok=True,parents=True)
 out=folder/(side+'.java')
 ref=r['commit' if side=='after' else 'parent']
 assert re.fullmatch('[0-9a-f]{40}',ref)
 url=f"https://raw.githubusercontent.com/{r['repo']}/{ref}/{r['path']}"
 if out.exists():b=out.read_bytes()
 else:
  for i in range(3):
   try:
    with urllib.request.urlopen(url,timeout=25) as resp:b=resp.read(1000000)
    break
   except OSError:
    if i==2:raise
    time.sleep(i+1)
 if hashlib.sha256(b).hexdigest()!=r[side+'_sha256']:raise ValueError('Unexpected bytes in '+str(out))
 if not out.exists():
  with out.open('xb') as f:f.write(b)
 return out
if __name__=='__main__':
 rows=json.loads((base/'real.json').read_text(encoding='utf8'))
 with concurrent.futures.ThreadPoolExecutor(4) as pool:
  for r in pool.map(fetch,[(r,s) for r in rows for s in ['before','after']]):print(r.parent.name,r.name,'verified',flush=True)
