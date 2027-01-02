from pathlib import Path
import runpy, os
for proj, func, value in [('python-tabulate','_afterpoint','12.34e5'),('python-tabulate','_afterpoint','1e3'),('tenacity','find_ordinal',111)]:
 for rev in ('before','after'):
  path=next((Path('/release/local/pairs')/proj).glob('*/'+rev+'.py'))
  print(proj,rev,func,repr(value),repr(runpy.run_path(str(path))[func](value)))
