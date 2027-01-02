"""Run the checked-in oracles. Java sources supplied as data are never compiled."""
import argparse,csv,json,re,tempfile,sys,hashlib
from pathlib import Path
from extract import ROOT,parse_files,compare,render
def expect(ok,msg):
    if not ok: raise ValueError(str(msg))

def read(p):return json.loads(p.read_text(encoding='utf8'))
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def save(p,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def check(r,v):
    e=v['edits'];s=r['methods']
    expect(v['changed_functions']==s,(s,v['changed_functions']))
    expect(v['changed_globals']==r.get('fields',[]),v['changed_globals'])
    if 'outside' in r:expect(r['outside'] in v['other_changes'],v['other_changes'])
    if not s and not r.get('fields'):expect(not e,e)
    if r.get('one'):expect(len(e)==1,e)
    if 'ops' in r:expect([a['op'] for a in e]==r['ops'],e)
    if 'kind' in r or 'op' in r:
        match=next((a for a in e if a['kind']==r.get('kind',a['kind']) and a['op']==r.get('op',a['op'])),None)
        expect(match is not None,[(a['kind'],a['op']) for a in e])
        for attr,name in [('old','before_src'),('new','after_src')]:
            if attr in r:expect(match[name]==r[attr],match[name])
        if 'line' in r:expect(match['after_range'][0]==r['line'],match['after_range'])
        if 'range_text' in r:
            a,b,c,d=match['after_range']
            line=r['after'].splitlines()[a-1].encode('utf-16-le')
            expect(line[2*(b-1):2*d].decode('utf-16-le')==r['range_text'],match)
    if 'guard' in r:expect(r['guard'] in e[0]['after_guards'],e[0]['after_guards'])
    if s:
        aft=v['methods'][s[0]]['after']
        for key in ('params','via'):
            if key in r:expect(v['input_slice'][s[0]][key]==r[key],v['input_slice'])
        for key,field in [('callers','callers'),('ambiguous','ambiguous_callers')]:
            if key in r:expect(aft[field]==r[key],aft[field])
        if 'calls' in r:expect([x['name'] for x in aft['calls']]==r['calls'],aft['calls'])

def fixtures(out):
    cases=read(ROOT/'tests/cases.json')
    with tempfile.TemporaryDirectory() as tmp:
        paths=[]
        for x in cases:
            for side in ['before','after']:
                p=Path(tmp)/(x['id']+'_'+side+'.java')
                p.write_bytes(x[side].encode('utf8'));paths.append(p)
        trees=parse_files(paths)
        checks=[]
        for i,x in enumerate(cases):
            try:
                try:v=compare(*paths[2*i:2*i+2],trees[2*i:2*i+2])
                except ValueError as ex:
                    if x.get('error','__UNEXPECTED__') not in str(ex):raise
                else:
                    expect('error' not in x,'Should have rejected')
                    check(x,v)
                status='PASS'
            except Exception as ex:
                status='FAIL '+str(ex)[:240]
                print(x['id'],status)
            checks.append(dict(id=x['id'],test=x['description'],result=status))
        save(out/'fixtures.csv',checks)
        n=sum(r['result']=='PASS' for r in checks)
        print(f'Fixtures {n}/{len(cases)}')
        expect(n==len(cases),'Regression failure')
    v=compare(ROOT/'examples/Before.java',ROOT/'examples/After.java')
    expect(set(v['changed_functions'])=={'Rates.added()','Rates.retired()','Rates.free(int)','Rates.limit()','Rates.fee(int)'},'Smoke test')
    dump(out/'example.json',v)
    (out/'example.txt').write_text(render(v)+'\n',encoding='utf8')
    print('Rates example: 5 changed methods')
    co=compare(ROOT/'examples/CheckoutBefore.java',ROOT/'examples/CheckoutAfter.java')
    key='Checkout.lateCheckoutRate(int,int)'
    expect(co['changed_functions']==[key] and len(co['edits'])==1,'Checkout target')
    expect(co['edits'][0]['before_src']=='<' and co['edits'][0]['after_src']=='<=','Checkout operator')
    expect(co['input_slice'][key]==dict(params=['hour','minute'],via=['t']),'Checkout slice')
    expect(co['callers'][key]==['Checkout.lateCheckoutFee(int,int,int)'],'Checkout callers')
    dump(out/'checkout_java.json',co)
    print('Checkout: threshold, two parameters, local variable and caller verified')

def norm(s):
    return re.sub(r'\s+','',s)

def real(out,folder,schema=False):
    from tools.jdk_reference import batch
    rows=read(ROOT/'real.json')
    paths=[folder/r['id'] for r in rows]
    for p,r in zip(paths,rows):
        for side in ('before','after'):
            f=p/(side+'.java')
            expect(hashlib.sha256(f.read_bytes()).hexdigest()==r[side+'_sha256'],f)
    reference={}
    errors={}
    for line in batch(paths).splitlines():
        if line.startswith('>>> '):
            current=line[4:]
            reference[current]=[]
        elif line.startswith('ERROR'):
            reference[current]=None
            errors[current]=line[6:]
        elif line.startswith(('INSERT\t','MODIFY\t','DELETE\t')) and reference[current] is not None:
            reference[current].append(line.split('\t')[1])
    summary=[];edits=[]
    if schema:
        from jsonschema import Draft202012Validator
        validate=Draft202012Validator(read(ROOT/'schema.json')).validate
    for start in range(0,len(paths),10):
        part=paths[start:start+10]
        files=[p/(side+'.java') for p in part for side in ('before','after')]
        trees=parse_files(files)
        for i,p in enumerate(part):
            r=rows[start+i]; targets=r['expected']
            result=compare(*files[2*i:2*i+2],trees[2*i:2*i+2])
            if schema:
                validate(result)
            actual=result['changed_functions']
            gold=sorted(x['method'] for x in targets)
            old=reference[r['id']]
            jdk='error' if old is None else 'match' if sorted(map(norm,old))==sorted(map(norm,gold)) else 'different'
            exact=sorted(map(norm,actual))==sorted(map(norm,gold))
            count=0
            for t in targets:
                side=t.get('side','after')
                code=(p/(side+'.java')).read_text(encoding='utf8').splitlines()
                expect(t['anchor'] in code[t['line']-1],t)
                found=[e for e in result['edits'] if e['function'] and norm(e['function'])==norm(t['method'])
                       and e[side+'_range'] and e[side+'_range'][0]<=t['line']<=e[side+'_range'][2]]
                count+=bool(found)
                edits.append(dict(id=r['id'],method=t['method'],side=side,target_line=t['line'],
                                  matched=int(bool(found)),ranges=' | '.join(e[side+'_lines'] for e in found),
                                  kinds=' | '.join(e['kind'] for e in found)))
            rec=dict(id=r['id'],project=r['repo'],file=Path(r['path']).name,targets=len(targets),
                found=len(actual),exact=int(exact),lines_hit=count,edit_count=len(result['edits']),jdk21=jdk,
                jdk_diagnostic=errors.get(r['id'],''),expected=' | '.join(gold),extracted=' | '.join(actual),link=r['link'])
            summary.append(rec)
            print(r['id'],'JavaParser',('OK' if exact and count==len(targets) else 'CHECK'),'| legacy JDK visitor:',jdk)
        del trees
    save(out/'real_summary.csv',summary);save(out/'locations.csv',edits)
    expect(all(r['exact'] and r['targets']==r['lines_hit'] for r in summary),'Check mismatches.')
    print('Real pairs:',len(summary),'| Projects:',len({r['project'] for r in summary}),'| Locations:',len(edits))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--real',action='store_true')
    ap.add_argument('--schema',action='store_true',help='Optional real-file JSON Schema validation, requires jsonschema')
    ap.add_argument('--local',type=Path,default=ROOT/'local')
    ap.add_argument('--out',type=Path,default=ROOT/'runs'/'check')
    args=ap.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    if args.real:real(args.out,args.local,args.schema)
    else:fixtures(args.out)
