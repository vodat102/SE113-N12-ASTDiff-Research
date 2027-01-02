"""D minus G paired design sensitivity, no model results or estimates as inputs."""
from pathlib import Path
import csv, numpy as np
from scipy.stats import t
def sims(n=20000):
 rng=np.random.default_rng(1203)
 for k,m in [(19,1),(30,1),(19,2),(19,3),(30,3),(50,3)]:
  for q in [.20,.40]:
   for delta in [0.,.10,.15]:
    for share in [0.,.25]:
     reject=degenerate=0
     def draw(shape):
      r=rng.random(shape)
      return (r<(q+delta)/2).astype(int)-( (r>=(q+delta)/2) & (r<q)).astype(int)
     critical=t.ppf(.975,k-1)
     for j in range(0,n,500):
      shape=(min(n-j,500),k,m,3)
      x=draw((shape[0],k,1,1)); y=draw((shape[0],k,m,1))
      scores=np.where(rng.random(shape)<share,x,np.where(rng.random(shape)<.5,y,draw(shape)))
      v=scores.mean((2,3))
      se=v.std(1,ddof=1)/np.sqrt(k)
      reject+=int(((se>1e-14)&(abs(v.mean(1))>critical*se)).sum())
      degenerate+=int((se<=1e-14).sum())
     p=reject/n
     yield [1203,n,k,m,k*m,3,q,delta,share,round(p,6),round(degenerate/n,6),round(np.sqrt(p*(1-p)/n),6)]
if __name__=='__main__':
 f=Path(__file__).resolve().parents[1]/'local/power.csv'
 f.parent.mkdir(exist_ok=True)
 with f.open('w',newline='') as g:
  w=csv.writer(g,lineterminator='\n')
  w.writerow('seed trials projects per_project pairs runs q delta share rejection_rate zero_var_rate mc_se'.split())
  w.writerows(sims())
 print(f)
