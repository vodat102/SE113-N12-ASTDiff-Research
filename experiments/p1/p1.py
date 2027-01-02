"""P1 frozen launcher. Python 3.10+. Generates only. Never executes generated files."""
import argparse,csv,sys,getpass,warnings,os,json,re,time,zipfile,sqlite3,io
from pathlib import Path
from contextlib import contextmanager
if sys.version_info<(3,10):sys.exit('Can Python 3.10 tro len')
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'engine'))
from inputs import materialize,fetch,require,sha
from p1_arms import render
from study import load,Ledger,advance,index,state,audit,enc,local,code

RUN=ROOT/'runs'
LIVE=RUN/'official'
@contextmanager
def exclusive():
    RUN.mkdir(exist_ok=True)
    with (RUN/'lock').open('a+b') as f:
        if f.tell()==0:f.write(b'0');f.flush()
        f.seek(0)
        try:
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError:raise ValueError('Another copy is running. Use only one window.')
        yield

def status(cfg,plan,records,now=None):
    now=time.time() if now is None else now
    by=index(records)
    done=0
    for name,m in cfg['models'].items():
        states=[state(s,by)[0] for s in plan if s['provider']==name]
        all_calls=[r for r in records if r['provider']==name and r['api_call']]
        recent=[r for r in all_calls if now-r['end']<86400]
        used=sum(r['accounted_tokens'] for r in recent)
        n=states.count('generated')+states.count('failed');done+=n
        print(f"{name.upper()} | closed {n}/399 | generated {states.count('generated')} | failed {states.count('failed')} | attempts {len(all_calls)}")
        print(f"  Last 24h on this PC: {len(recent)}/55 requests, {used} tokens (including reservations).")
        if recent:
            print('  First 24h release:',local(recent[0]['end']+86401))
            print('  Full local window clear:',local(recent[-1]['end']+86401))
        if 'pending' in states:print('  UNKNOWN: inspect before using resolve. No automatic resend.')
        if 'model_mismatch' in states:print('  BLOCKED: model version mismatch.')
    print('P1 COMPLETE' if done==len(plan) else 'P1 IN PROGRESS',done,'/',len(plan))
    return done

def export(plan,records,tag,folder=RUN):
    if not records:return
    by=index(records)
    final=all(state(s,by)[0] in ('generated','failed') for s in plan)
    body=''.join(enc(r)+'\n' for r in records)
    if re.search(r'gsk_[A-Za-z0-9_-]{15,}|AIza[A-Za-z0-9_-]{30,}|Bearer [a-zA-Z0-9_-]{20,}',body):
        raise ValueError('Possible secret in output. Stop and review locally.')
    metadata=enc(dict(freeze_sha256=tag,records_sha256=sha(body),mode='HELD_OUT',complete=final,attempt_rows=len(records)))
    folder.mkdir(exist_ok=True,parents=True)
    name='P1_FINAL.zip' if final else 'P1_PROGRESS.zip'
    target=folder/name
    tmp=target.with_suffix('.part')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('metadata.json',metadata)
        z.writestr('records.jsonl',body)
    tmp.replace(target)
    print('Export:',target)
    if final and (folder/'P1_PROGRESS.zip').exists():print('P1_PROGRESS.zip is older. Use only P1_FINAL.zip.')

def demo(plan,data):
    n=0
    for s in plan:
        prev=None
        for j,stage in enumerate(s['stages']):
            text=render(data[s['pool_id']],s['arm'],j,prev)
            require(len(text.encode())<=16384,'Demo guard')
            prev='Synthetic stage one. No tests or predictions.' if j==0 and len(s['stages'])>1 else '```python\ndef test_example():\n    assert True\n```'
            n+=1
        require(code(prev),'Parser failure')
    print(f'DRY RUN OK | {len(plan)} slots | {n} stages | API calls: 0')
    print('Synthetic replies only. No HELD_OUT output.')

def resolve(db,history):
    items=[(i,r) for i,r in enumerate(history,1) if r['status']=='pending']
    if not items:print('No unresolved attempt.');return
    for i,r in items:
        print('Uncertain delivery:',r['slot_id'],r['stage'],r['time_utc'])
        print('Check provider usage. No repeat. Closing records this slot as OTHER permanently.')
        if input('Type CLOSE UNKNOWN to mark as lost or press Enter to cancel: ').strip()!='CLOSE UNKNOWN':return
        r.update(status='failed',error='unresolved_delivery',resolution_utc=time.time())
        db.save(r,i)

def get_key(who):
    with warnings.catch_warnings():
        warnings.simplefilter('error',getpass.GetPassWarning)
        key=getpass.getpass('Paste '+('GROQ_API_KEY' if who=='groq' else 'GEMINI_API_KEY')+' (hidden), then Enter: ').strip()
    require(16<=len(key)<=512 and key.isascii() and not any(c.isspace() for c in key) and
            ('gsk_'==key[:4])==(who=='groq') and not key.startswith(('sk-','"',"'",'Bearer')),'Check key type. Paste only the requested key.')
    return key

def live(args,cfg,plan,tag,records,db,data):
    require(sys.stdin.isatty(),'Run in PowerShell, no pipe or notebook.')
    by=audit(plan,data,records,cfg)
    require(all(r['status'] not in ('pending','model_mismatch') for r in records),'Unresolved result. Run status and read BAT_DAU.txt.')
    eligible=[s for s in plan if (args.command!='start' or s['block']==1) and
              args.only in ('both',s['provider']) and state(s,by)[0]=='next']
    if (ROOT/'PAUSE.txt').exists():print('PAUSED. Remove PAUSE.txt when ready.');return
    if not eligible:
        print('No work here. If block 1 is closed, the next command is: py p1.py run')
        return
    chosen=list(dict.fromkeys(s['provider'] for s in eligible))
    if args.command=='run' and not records:
        print('Use py p1.py start for the first official block.');return
    if args.command=='run' and any(s['block']==1 for s in eligible):
        print('Finish the first block with py p1.py start.');return
    print('LIVE HELD_OUT | '+', '.join(chosen)+' | '+('first block only' if args.command=='start' else 'up to local limits'))
    print('Sends the selected public code to these providers. No billing check is possible here.')
    print('Only continue on verified Free Tier / Free Plan, with input sharing allowed and quota available.')
    print('Max 55 attempts/provider in rolling 24 h. Use PAUSE.txt to stop after a request.')
    if input('Type FREE to confirm, Enter to cancel: ').strip()!='FREE':return
    keys={w:get_key(w) for w in chosen}
    paused=set()
    counts={w:0 for w in chosen}
    try:
        for s in eligible:
            who=s['provider']
            if who in paused:continue
            while state(s,by)[0]=='next':
                if (ROOT/'PAUSE.txt').exists():
                    print('Paused. Remove PAUSE.txt to resume.');return
                if counts[who]>=args.limit:paused.add(who);break
                stop=advance(s,by,records,db,data,cfg,keys[who])
                if stop:
                    print(who,stop,flush=True)
                    if stop.startswith(('UNKNOWN','MODEL')):return
                    paused.add(who);break
                counts[who]+=records[-1]['api_call']
            if len(paused)==len(chosen):break
    finally:keys.clear()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('command',nargs='?',default='check',choices=['check','prepare','demo','start','run','status','export','resolve'])
    ap.add_argument('--only',choices=['both','gemini','groq'],default='both')
    ap.add_argument('--limit',type=int,default=55,help='Lower per-provider attempt ceiling for this invocation')
    a=ap.parse_args()
    require(1<=a.limit<=55,'Use limit 1..55')
    cfg,plan,tag=load()
    print('P1 FREEZE OK |',tag[:16],'| 19 pairs | 798 slots | 1254 planned stages')
    if a.command=='check':
        print('Integrity check only | API calls: 0');return
    with exclusive():
        if a.command in ('start','run') and not (LIVE/'study.sqlite3').exists() and any(RUN.glob('P1_*.zip')):
            raise ValueError('Existing export but missing DB. Restore the original runs folder.')
        if a.command=='prepare':
            print('Preparing 19 public pairs. No model calls. Do not paste any keys.')
            fetch()
        if a.command in ('demo','prepare','start','run'):
            require((ROOT/'local/pairs').exists(),'Run py p1.py prepare first')
            data=materialize()
            if a.command in ('demo','prepare'):demo(plan,data);return
        if a.command in ('status','export') and not (LIVE/'study.sqlite3').exists() and not (LIVE/'started').exists():
            status(cfg,plan,[]);return
        db=Ledger(LIVE,tag)
        try:
            hist=db.read()
            if a.command in ('start','run'):live(a,cfg,plan,tag,hist,db,data)
            if a.command=='resolve':resolve(db,hist)
        finally:
            hist=db.read();db.close()
            status(cfg,plan,hist)
            if a.command!='status':export(plan,hist,tag)
if __name__=='__main__':
    try:main()
    except KeyboardInterrupt:sys.exit('Stopped. Check py p1.py status before resuming.')
    except (ValueError,OSError,RuntimeError,sqlite3.Error,EOFError,getpass.GetPassWarning) as ex:
        sys.exit('PAUSED: '+str(ex))
