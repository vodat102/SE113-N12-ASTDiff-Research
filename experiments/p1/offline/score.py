"""Use inside a fresh offline evaluation sandbox with no private mounts."""
import sys,os,socket,tempfile,shutil,json,platform,importlib.metadata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'engine'),str(ROOT/'offline/src')]
from study import load,state,enc,code,require
from inputs import materialize
from bundle import unpack
import p1_eval,aggregate_p1,extras

def main():
    require(sys.platform=='linux' and os.getenv('REQUIRE_OFFLINE')=='1' and os.getenv('PYTEST_DISABLE_PLUGIN_AUTOLOAD')=='1'
        and not any(any(t in k.upper() for t in ('API_KEY','TOKEN','SECRET','PASSWORD')) for k in os.environ)
        and {line.split(':',1)[0].strip() for line in Path('/proc/net/dev').read_text().splitlines()[2:]}=={'lo'},'Use isolated Linux with no network interfaces or credentials')
    dest=Path(sys.argv[2])
    require(not dest.exists(),'Choose a fresh output directory')
    cfg,plan,tag=load()
    records,by=unpack(sys.argv[1],plan,tag,materialize(),cfg)
    with tempfile.TemporaryDirectory() as t:
        base=Path(t)
        (base/'config.json').write_text('{"mode":"HELD_OUT"}')
        shutil.copyfile(ROOT/'design/plan.jsonl',base/'plan.jsonl')
        (base/'requests.jsonl').write_text(''.join(enc(r)+'\n' for r in records),encoding='utf8')
        for s in plan:
            outcome,j,raw=state(s,by)
            if outcome!='generated':continue
            k=s['slot_id']
            for path,text in [(base/'calls'/k/s['stages'][j]/'response.txt',raw),(base/'generated_tests'/k/'test_generated.py',code(raw))]:
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text(text,encoding='utf8')
        p1_eval.evaluate(base)
        aggregate_p1.main(base)
        out=base/'evaluation_repro'
        extras.extra(out,cfg['models']['gemini']['id'])
        versions={n:importlib.metadata.version(n) for n in [s.split('==')[0] for s in (ROOT/'design/requirements.txt').read_text().splitlines() if s]}
        (out/'environment.json').write_text(json.dumps(dict(python=platform.python_version(),packages=versions,freeze=tag),indent=2))
        shutil.copytree(out,dest)
if __name__=='__main__':main()
