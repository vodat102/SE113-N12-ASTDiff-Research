"""Python-only verification. Use --run to launch the local JVM and rerun the fixtures."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
E=ROOT/'evidence'
def check(cond,label):
    if not cond:raise ValueError(label)
def data(name):return json.loads((ROOT/name).read_text(encoding='utf8'))
def csvrows(name):
    with (E/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def verify():
    paths=set()
    for line in (ROOT/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
        h,k=line.split('  ',1)
        p=(ROOT/k).resolve()
        check(ROOT in p.parents and k not in paths and hashlib.sha256(p.read_bytes()).hexdigest()==h,k)
        paths.add(k)
    check({'src/JavaTree.java','extract.py','lib/javaparser-core-3.26.3.jar','schema.json','real.json'}<=paths,'manifest')
    cases=data('tests/cases.json')
    fixes=csvrows('fixtures.csv')
    check(len(cases)==len(fixes)==40 and [(x['id'],x['description'],'PASS') for x in cases]==[(x['id'],x['test'],x['result']) for x in fixes],'fixture evidence')
    rows=csvrows('real_summary.csv')
    pins=data('real.json')
    check(len(pins)==len(rows)==20 and len({p['commit'] for p in pins})==20 and len({p['repo'] for p in pins})==8,'pins')
    expected=[]
    for p,r in zip(pins,rows):
        check(r['id']==p['id'] and r['link']==p['link'] and r['project']==p['repo'],p['id'])
        check(int(r['targets'])==int(r['found'])==int(r['lines_hit'])==len(p['expected']) and r['exact']=='1',p['id'])
        expected.extend((p['id'],x['method'],str(x['line']),x.get('side','after')) for x in p['expected'])
    check(len(expected)==22 and expected==[(x['id'],x['method'],x['target_line'],x['side']) for x in csvrows('locations.csv') if x['matched']=='1'],'positions')
    check([r['id'] for r in rows if r['jdk21']=='error']==['J19','J20'],'legacy check')
    check(len(data('evidence/python_check.json')['validated'])==15,'Python evidence')
    for lang in ('python','java'):
        o=data('evidence/checkout_'+lang+'.json')
        check(set(data('schema.json')['required'])<=o.keys(),'shared fields')
        check(len(o['changed_functions'])==len(o['edits'])==1,lang)
        f=o['changed_functions'][0]
        check(set(o['input_slice'][f]['params'])=={'hour','minute'} and o['input_slice'][f]['via']==['t'] and len(o['callers'][f])==1,lang)
    print('OK -',len(paths),'files verified')
    print('Saved evidence: 40/40 fixtures | 20/20 real pairs | 8 projects | 22/22 target lines')
    print('TASK06 CHECK OK | API calls: 0',flush=True)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--run',action='store_true',help='Rerun synthetic fixtures with JDK 21')
    args.add_argument('--real',action='store_true',help='Rerun using downloaded and verified sources')
    cfg=args.parse_args()
    try:
        verify()
        if cfg.run or cfg.real:
            if not shutil.which('java'):
                sys.exit('Chua tim thay Java. Cai JDK 21 va mo lai PowerShell.')
            if cfg.real and not (ROOT/'local/J20/after.java').exists():
                sys.exit('Can tai ma nguon truoc bang py fetch.py')
            for is_real in ([False] if cfg.run else [])+([True] if cfg.real else []):
                cmd=[sys.executable,'-B',str(ROOT/'validate.py')]
                if is_real:cmd.append('--real')
                subprocess.run(cmd,cwd=ROOT,check=True)
                names=['real_summary.csv','locations.csv'] if is_real else ['fixtures.csv','example.json','example.txt','checkout_java.json']
                for k in names:
                    a=(ROOT/'runs/check'/k).read_text(encoding='utf-8-sig')
                    b=(E/k).read_text(encoding='utf-8-sig')
                    check(a==b,'Local output differs in '+k)
                print('TASK06 '+('REAL' if is_real else 'JAVA')+' REPLAY OK')
    except (ValueError,OSError,subprocess.CalledProcessError) as err:
        sys.exit('CHECK FAILED - '+str(err))
