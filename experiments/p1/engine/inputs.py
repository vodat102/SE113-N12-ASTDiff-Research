"""Pin all public inputs. Never import target files or consult the evaluator."""
import sys,csv,json,hashlib,re,difflib,urllib.request,time,concurrent.futures
from pathlib import Path
from p1_arms import ARM,render
ROOT=Path(__file__).resolve().parents[1]
DESIGN=ROOT/'design'
PAIRS=ROOT/'local/pairs'
def read(p): return json.loads(p.read_text(encoding='utf8'))
def sha(s):return hashlib.sha256(s if isinstance(s,bytes) else s.encode('utf8')).hexdigest()
def require(x,msg):
    if not x:raise ValueError(msg)
def rows():
    with (DESIGN/'exploratory.csv').open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def load_file(p,h):
    b=p.read_bytes()
    require(sha(b)==h,'Unexpected source bytes: '+p.name)
    return b
def fetch_one(row):
    folder=PAIRS/row['project']/row['change']
    folder.mkdir(parents=True,exist_ok=True)
    for v in ('before','after'):
        url='https://raw.githubusercontent.com/'+row['repository']+'/'+row[v+'_sha']+'/'
        for suffix,key,ref in [('.py',v+'_sha256','path'),('.license',v+'_license_sha256',v+'_license_path')]:
            p=folder/(v+suffix)
            if p.exists():load_file(p,row[key]);continue
            for j in range(3):
                try:
                    with urllib.request.urlopen(url+row[ref],timeout=35) as stream:
                        b=stream.read(400000)
                    require(sha(b)==row[key],'Source checksum mismatch '+row['pool_id'])
                    tmp=p.with_suffix(p.suffix+'.part')
                    tmp.write_bytes(b);tmp.replace(p);break
                except OSError:
                    if j==2:raise ValueError('Download failed '+row['pool_id']+'. Check network. Retry prepare.')
                    time.sleep(2**j)
    return row['pool_id']
def fetch():
    with concurrent.futures.ThreadPoolExecutor(4) as workers:
        for name in workers.map(fetch_one,rows()):print(name,'verified',flush=True)

def materialize():
    result={}
    specs=read(DESIGN/'templates.json')
    for r in rows():
        k=r['pool_id']
        spec=specs[k]
        folder=PAIRS/r['project']/r['change']
        def source(v):
            load_file(folder/(v+'.license'),r[v+'_license_sha256'])
            return load_file(folder/(v+'.py'),r[v+'_sha256']).decode('utf8').replace('\r\n','\n')
        a,b=source('before'),source('after')
        rec=dict(id=r['change'],project=r['project'],entry=r['entry'],before_code=a,after_code=b,
                 line_diff=''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),'before.py','after.py',n=3)),
                 delta_ast=spec['delta_ast'])
        for arm,stages in ARM.items():
            for i,stage in enumerate(stages):
                marker='__PLACEHOLDER_FOR_PREVIOUS_OUTPUT__' if i else None
                prompt=render(rec,arm,i,marker)
                require(sha(prompt)==spec['hashes'][arm+'_'+stage],k+' changed template '+arm)
                require(not any(t in prompt for t in [r['change'],r['before_sha'],r['after_sha'],'test_witness','observations.csv','### ΔAST '+k]),'Metadata in prompt')
        result[k]=rec
    require(len(result)==19,'Invalid split')
    return result
