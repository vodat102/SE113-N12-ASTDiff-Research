"""Check published statistics from suite labels only. No API, project source or generated test is needed."""
import sys,tempfile,json,csv,shutil
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src/'offline/src'))
import aggregate_p1 as agg,extras
def read(p):
 with p.open(encoding='utf8') as f:return list(csv.DictReader(f))
def main():
 evidence=src/'evidence'
 with tempfile.TemporaryDirectory() as d:
  work=Path(d)
  out=work/'evaluation_repro';out.mkdir()
  shutil.copyfile(src/'design/plan.jsonl',work/'plan.jsonl')
  data=read(evidence/'suite_labels.csv')
  plan={x['slot_id']:x for x in map(json.loads,(work/'plan.jsonl').read_text().splitlines())}
  assert len(data)==len({s['slot_id'] for s in data})==len(plan)==798
  for r in data:
   assert all(str(plan[r['slot_id']][k])==r[k] for k in ['model','arm','project','change','run'])
   assert r['outcome'] in {'DETECT','BROKEN','NEUTRAL','OTHER'}
  agg.save(out/'per_suite.csv',data)
  # This replay uses suite-level results only. The unused case and usage outputs stay temporary.
  (out/'per_test.csv').write_text('slot_id\n')
  agg.main(work)
  extras.extra(out,'gemini-3.5-flash-lite')
  for name in ['summary.csv','contrasts.csv','mcnemar.csv','by_kind.csv','size_sensitivity.csv']:
   if read(out/name)!=read(evidence/name):raise ValueError('Mismatch in '+name)
  here=json.loads((out/'primary.json').read_text())
  want=json.loads((evidence/'primary.json').read_text())
  for k in want:
   if isinstance(want[k],list): assert max(abs(x-y) for x,y in zip(want[k],here[k]))<1.e-9
   elif isinstance(want[k],float):assert abs(want[k]-here[k])<1.e-9
   else:assert want[k]==here[k]
  for model in sorted(set(x['model'] for x in data)):
   print(model, {a:sum(x['outcome']=='DETECT' for x in data if x['model']==model and x['arm']==a) for a in 'ABCDEFG'})
  print('PASS: 798 labels, primary test, 42 summaries, 936 contrast rows, 6 McNemar rows, 70 strata and 24 size checks.')
if __name__=='__main__':main()
