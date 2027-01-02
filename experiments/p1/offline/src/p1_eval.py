"""Evaluate one saved suite per slot. Use an isolated offline environment only."""
import csv, json, os, sys, hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import p0_eval as rules
ROOT=Path(__file__).resolve().parents[2]

def read(path):
    return [json.loads(x) for x in path.read_text(encoding='utf8').split('\n') if x]

def write(path, data, names):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,names,extrasaction='ignore',lineterminator='\n')
        w.writeheader()
        w.writerows(data)

def evaluate(base):
    cfg=json.loads((base/'config.json').read_text())
    slots=read(base/'plan.jsonl')
    log=read(base/'requests.jsonl') if (base/'requests.jsonl').exists() else []
    if len({s['slot_id'] for s in slots})!=len(slots):
        raise ValueError('Duplicate slot')
    def score(s):
        k=s['slot_id']
        path=base/'generated_tests'/k/'test_generated.py'
        pair=ROOT/'tv3_astdiff/dataset/pairs'/s['change'] if s['project']=='HMS' else (
            ROOT/'local/pairs'/s['project']/s['change'])
        meta={key:s[key] for key in ['slot_id','project','change','model','run','arm']}
        meta.update(mode=cfg['mode'])
        suite=dict(meta,requested_cases=s['requested_cases'],test_path=path.relative_to(base).as_posix())
        last=[r for r in log if r['slot_id']==k]
        if not path.is_file():
            why='generation_error' if last and (last[-1]['status']!='ok' or last[-1]['stage']!=s['stages'][-1]) else 'missing'
            if last and last[-1]['status']=='ok' and last[-1]['stage']==s['stages'][-1]:
                import re
                saved=base/'calls'/k/s['stages'][-1]/'response.txt'
                if saved.exists() and len(re.findall(r'```(?:python|py)?[ \t]*\n(.*?)```',saved.read_text(encoding='utf8'),re.S|re.I))!=1:
                    why='generation_error'
            return dict(suite,outcome='OTHER',generation_status=why,reason=(last[-1].get('error') if last else None) or why,any_hit='NA',
                        size_ok='NA',n_cases_after='NA',n_strict_hits='NA',n_functions='NA',
                        smell_count='NA',smelly_functions='NA',parse_ok='NA'),[]
        if not last or last[-1]['stage']!=s['stages'][-1] or last[-1]['status']!='ok':
            raise ValueError('Unverified final stage '+k)
        raw=(base/'calls'/k/s['stages'][-1]/'response.txt').read_text(encoding='utf8')
        if hashlib.sha256(raw.encode()).hexdigest()!=last[-1]['response_sha']:
            raise ValueError('Corrupt response '+k)
        import re
        blocks=re.findall(r'```(?:python|py)?[ \t]*\n(.*?)```',raw,re.S|re.I)
        if len(blocks)!=1 or blocks[0].strip()!=path.read_text(encoding='utf8').strip():
            raise ValueError('Test differs from final response '+k)
        for name in ('before.py','after.py'):
            if not (pair/name).is_file():
                raise FileNotFoundError(pair/name)
        before,after=[rules.run_version(str(pair/n),[str(path)],missing_raise_is_fail=True)
                      for n in ['before.py','after.py']]
        label,reason,hit,n,details=rules.classify_suite(before,after)
        valid=bool(after) and not any(t in rules.SPECIAL or v=='collect_error' for t,v in after.items())
        nf,flags,smelly,parse=rules.count_functions_and_smells(str(path),str(pair/'after.py'))
        suite.update(generation_status='ok',outcome=label,reason=reason,any_hit=hit,n_strict_hits=n,
                     n_functions=nf,n_cases_after=len(after) if valid else 'NA',
                     size_ok=int(len(after)==s['requested_cases']) if valid else 'NA',
                     smell_count=flags,smelly_functions=smelly,parse_ok=int(parse))
        return suite,[dict(meta,**t) for t in details]
    with ThreadPoolExecutor(max_workers=2) as pool:
        result=list(pool.map(score,slots))
    out=base/'evaluation_repro'
    out.mkdir(exist_ok=True)
    write(out/'per_suite.csv',[u for u,_ in result],list(result[0][0]))
    fields=['slot_id','project','change','model','run','arm','mode','nodeid','before','after','strict_hit','reason']
    write(out/'per_test.csv',[t for _,ts in result for t in ts],fields)
    print(cfg['mode'],'suites',len(result),'paired cases',sum(len(t) for _,t in result))

if __name__=='__main__':
    if os.getenv('REQUIRE_OFFLINE')!='1' or any(os.getenv(k) for k in ['GEMINI_API_KEY','OPENAI_API_KEY']):
        sys.exit('Use reproduce_p1.sh inside the offline environment')
    evaluate(Path(sys.argv[1]))
