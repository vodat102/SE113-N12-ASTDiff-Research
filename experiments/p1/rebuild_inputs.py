"""Restore local third-party modules and exact templates from pinned upstream sources.
Run on a clean machine with Python 3.12.16. This step uses no model API.
"""
import sys,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(R/'engine'))
import delta_ast,inputs,study
from p1_arms import ARM,render
def main():
 lock=R/'freeze.json'
 if inputs.sha(lock.read_bytes())!='e2c403f1690d4074360e2d4aeb5ffd7e8c14c3a88c9367014f97f68997f5b6dd':raise ValueError('Unexpected release')
 hashes=json.loads(lock.read_text())['files']
 name='design/templates.json'
 for path,h in hashes.items():
  if path!=name:inputs.load_file(R/path,h)
 if '--fetch' in sys.argv:inputs.fetch()
 templates={}
 for row in inputs.rows():
  pid=row['pool_id']
  folder=inputs.PAIRS/row['project']/row['change']
  def read(v):return inputs.load_file(folder/(v+'.py'),row[v+'_sha256']).decode('utf8').replace('\r\n','\n')
  a,b=read('before'),read('after')
  slice_=delta_ast.render(delta_ast.extract(a,b),pid,b).partition('\n')[2]
  templates[pid]=dict(delta_ast=slice_,hashes=json.loads((R/'template_digests.json').read_text())[pid])
 raw=(json.dumps(templates,ensure_ascii=False,indent=2)+'\n').encode()
 if inputs.sha(raw)!=hashes[name]:raise ValueError('Template mismatch. Do not edit freeze.json. Check Python version and sources.')
 f=R/name
 if f.exists():inputs.load_file(f,hashes[name])
 else:
  with f.open('xb') as out:out.write(raw)
 study.load();inputs.materialize()
 print('Verified 19 pairs, 209 templates and all frozen files. Model API calls: 0')
if __name__=='__main__':main()
