from pathlib import Path
import csv,json,math
from statistics import mean
from aggregate_p1 import save,COMPARISONS
from p1_primary import primary
def extra(out,reference):
    with (out/'per_suite.csv').open(encoding='utf8') as f:rows=list(csv.DictReader(f))
    try:ans=primary([r for r in rows if r['model']==reference])
    except ValueError as e:
        if 'Degenerate' not in str(e):raise
        ans=dict(suppressed=str(e))
    (out/'primary.json').write_text(json.dumps(dict(model=reference,contrast='D-G',exploratory=True,**ans),indent=2))
    with (Path(__file__).resolve().parents[2]/'design/exploratory.csv').open(encoding='utf-8-sig') as f:
        kinds={r['project']:r['kind'] for r in csv.DictReader(f)}
    strata=[]
    for model,arm,kind in sorted({(x['model'],x['arm'],kinds[x['project']]) for x in rows}):
        g=[x for x in rows if (x['model'],x['arm'],kinds[x['project']])==(model,arm,kind)]
        strata.append(dict(model=model,arm=arm,kind=kind,projects=len(set(x['project'] for x in g)),scheduled=len(g),detect=sum(x['outcome']=='DETECT' for x in g)))
    save(out/'by_kind.csv',strata)
    tests=[];sens=[]
    for m in sorted(set(x['model'] for x in rows)):
        data={(x['project'],int(x['run']),x['arm']):x for x in rows if x['model']==m}
        ps=sorted({x for x,j,a in data})
        def v(p,j,a):return int(data[p,j,a]['outcome']=='DETECT')
        group=[]
        for j in (1,2,3):
            deltas=[v(p,j,'D')-v(p,j,'G') for p in ps]
            b=deltas.count(1);c=deltas.count(-1);n=b+c
            prob=min(1.,2*sum(math.comb(n,i) for i in range(min(b,c)+1))/2**n)
            group.append(dict(model=m,run=j,D_only=b,G_only=c,p_exact=prob))
        floor=0.
        for i,x in enumerate(sorted(group,key=lambda x:x['p_exact'])):
            floor=max(floor,min(1.,(3-i)*x['p_exact']));x['p_holm']=floor
        tests.extend(group)
        for name,weights in COMPARISONS.items():
            vals=[];n=0
            for p in ps:
                keep=[sum(v(p,j,a)*w for a,w in weights.items()) for j in (1,2,3)
                      if all(data[p,j,a]['size_ok']!='0' for a in weights)]
                if keep:vals.append(mean(keep));n+=len(keep)
            sens.append(dict(model=m,contrast=name,pairs_retained=len(vals),blocks_retained=n,effect_pp=100*mean(vals) if vals else None))
    save(out/'mcnemar.csv',tests)
    save(out/'size_sensitivity.csv',sens)
