"""Project-clustered primary test of the change-weighted mean D-G. Optional SciPy dependency."""
import csv, json, math, sys
from pathlib import Path
from statistics import mean
from collections import defaultdict

def primary(rows):
    if not rows or {r['mode'] for r in rows}!={'HELD_OUT'} or len({r['model'] for r in rows})!=1:
        raise ValueError('Primary inference requires a single held-out model')
    groups=defaultdict(list)
    grid=defaultdict(dict)
    for r in rows:
        if r['arm'] in ('D','G'):
            key=r['project'],r['change']
            subkey=int(r['run']),r['arm']
            if subkey in grid[key] or r['outcome'] not in {'DETECT','OTHER','NEUTRAL','BROKEN'}:
                raise ValueError('Invalid primary outcome or duplicate')
            grid[key][subkey]=int(r['outcome']=='DETECT')
    for (project,change),v in grid.items():
        if set(v)!={(j,a) for j in range(1,4) for a in ('D','G')}:
            raise ValueError('Need three paired runs')
        groups[project].append(mean(v[j,'D']-v[j,'G'] for j in range(1,4)))
    n,k=len(grid),len(groups)
    if k<10:
        raise ValueError('Exploratory only: too few projects for planned cluster test')
    from scipy.stats import t
    avg=mean(x for g in groups.values() for x in g)
    se=math.sqrt(k/(k-1)*sum(sum(x-avg for x in g)**2 for g in groups.values()))/n
    if se<=1e-14:
        raise ValueError('Degenerate cluster variance')
    band=t.ppf(.975,k-1)*se
    return dict(projects=k,changes=n,df=k-1,effect_pp=100*avg,ci95_pp=[100*(avg-band),100*(avg+band)],
                p_two_sided=2*t.sf(abs(avg/se),k-1))
if __name__=='__main__':
    data=list(csv.DictReader(Path(sys.argv[1]).open(encoding='utf8')))
    print(json.dumps(primary([r for r in data if r['model']==sys.argv[2]]),indent=2))
