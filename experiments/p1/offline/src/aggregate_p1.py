"""Summaries from saved results. Never pool different models or count runs as independent changes."""
import csv, json, math, random, sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

COMPARISONS={'D-G':{'D':1,'G':-1},'C-A':{'C':1,'A':-1},'C-B':{'C':1,'B':-1},
 'F-D':{'F':1,'D':-1},'F-E':{'F':1,'E':-1},'D-A':{'D':1,'A':-1},
 'E-B':{'E':1,'B':-1},'F-C':{'F':1,'C':-1},'B-A':{'B':1,'A':-1},
 'E-D':{'E':1,'D':-1},'(F-D)-(C-A)':{'F':1,'D':-1,'C':-1,'A':1},
 '(F-E)-(C-B)':{'F':1,'E':-1,'C':-1,'B':1}}
def save(path,rows,fields=None):
    with path.open('w',encoding='utf8',newline='') as out:
        w=csv.DictWriter(out,fields or list(rows[0]),lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k:('NA' if v is None else v) for k,v in row.items()})

def interval(values,seed=1203,n=10000):
    # Threshold proposed for screening. Suppress inference for a single course project.
    if len(values)<10:
        return None,None
    rng=random.Random(seed)
    clusters=list(values.values())
    def draw():
        groups=rng.choices(clusters,k=len(clusters))
        return 100*mean(v for group in groups for v in rng.choices(group,k=len(group)))
    dist=sorted(draw() for _ in range(n))
    return tuple(round(dist[i],3) for i in [int(.025*n),int(.975*n)-1])

def contrasts(rows):
    data=defaultdict(lambda: defaultdict(lambda: defaultdict(dict)))
    for s in rows:
        a=data[s['model']][s['project'],s['change']][s['run']]
        if s['arm'] in a:
            raise ValueError('Duplicate arm within block')
        a[s['arm']]=int(s['outcome']=='DETECT')
    result=[]
    for model,changes in sorted(data.items()):
        for name,coeff in COMPARISONS.items():
            groups=defaultdict(list)
            runs=set().union(*(set(v) for v in changes.values()))
            for (project,change),rep in changes.items():
                if set(rep)!=runs or any(set(r)!=set('ABCDEFG') for r in rep.values()):
                    raise ValueError('Incomplete factorial grid. Supply explicit OTHER slots.')
                groups[project].append(mean(sum(r[k]*w for k,w in coeff.items()) for r in rep.values()))
            allv=[v for g in groups.values() for v in g]
            lo,hi=interval(groups)
            for scope,v in [('all',allv)]+[('only:'+k,g) for k,g in sorted(groups.items())]+[
                    ('omit:'+k,[v for j,g in groups.items() if j!=k for v in g]) for k in sorted(groups) if len(groups)>1]:
                result.append(dict(mode=rows[0]['mode'],model=model,contrast=name,scope=scope,
                      n_changes=len(v),effect_pp=round(100*mean(v),4),
                      lower95=lo if scope=='all' else None,upper95=hi if scope=='all' else None))
    return result

def main(base):
    out=base/'evaluation_repro'
    def read(n):
        with (out/n).open(encoding='utf8') as f:
            return list(csv.DictReader(f))
    data=read('per_suite.csv')
    plan=[json.loads(x) for x in (base/'plan.jsonl').read_text(encoding='utf8').splitlines()]
    if sorted(a['slot_id'] for a in data)!=sorted(s['slot_id'] for s in plan):
        raise ValueError('Does not reconcile to plan')
    groups=defaultdict(list)
    for row in data:
        groups[row['model'],row['arm'],row['run']].append(row)
    summary=[]
    for (model,arm,run),group in sorted(groups.items()):
        counts={k:sum(s['outcome']==k for s in group) for k in ('DETECT','BROKEN','NEUTRAL','OTHER')}
        summary.append(dict(mode=group[0]['mode'],model=model,arm=arm,run=run,scheduled=len(group),
            **counts,any_hit=sum(s['any_hit']=='1' for s in group),
            observable=sum(s['any_hit']!='NA' for s in group),
            observed_cases=sum(int(s['n_cases_after']) for s in group if s['n_cases_after']!='NA'),
            wrong_size=sum(s['size_ok']=='0' for s in group)))
    save(out/'summary.csv',summary)
    save(out/'contrasts.csv',contrasts(data))
    claims=[]
    by_id={s['slot_id']:s for s in data}
    for t in read('per_test.csv'):
        k=t['slot_id']
        if by_id[k]['arm'] in 'DEF':
            claims.append(dict(mode=t['mode'],slot_id=k,rationale_id=k+'/rationale',claim_id='',
                input='',prediction='',evidence='',assertion='',nodeid=t['nodeid'],
                before=t['before'],after=t['after'],strict_hit=t['strict_hit'],
                status='UNREVIEWED',copied='UNKNOWN'))
    save(out/'claims.csv',claims,['mode','slot_id','rationale_id','claim_id','input','prediction','evidence',
        'assertion','nodeid','before','after','strict_hit','status','copied'])
    requests=base/'requests.jsonl'
    log=[json.loads(x) for x in requests.read_text(encoding='utf8').strip().split('\n')] if requests.exists() else []
    columns=['mode','slot_id','model','version','stage','attempt','api_call','time_utc','elapsed_ms',
             'input_tokens','visible_tokens','reasoning_tokens','output_incl_reasoning','output_cap',
             'reserved_usd','estimated_usd','price_date','status','error']
    rows=[{k:r.get(k) for k in columns} for r in log]
    for r in rows:
        r['headroom_usd']=None if r['estimated_usd'] is None else round(r['reserved_usd']-r['estimated_usd'],9)
    save(out/'usage.csv',rows,columns+['headroom_usd'])
    print(data[0]['mode'],'summary',len(summary),'claims pending',len(claims),'request rows',len(log))

if __name__=='__main__':
    main(Path(sys.argv[1]))
