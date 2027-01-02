"""P1-S3 | schedule-only amendment for the existing P1 Freeze project.
Python 3.10+. Copy next to p1.py. Keep the prior p1_nhanh.py unchanged. No model calls unless 'run' + interactive FREE.
Run 'status' first. Gemini S2 pacing stays. Groq daily quotas are authoritative at the server.
No account switching, no probing. Stops that provider on HTTP errors or reported zero daily requests.
The original minute guards and study retry ceiling still apply. No automatic HTTP retry.
Do not rename or replace the frozen files.
"""
import argparse, calendar, datetime as dt, getpass, hashlib, json, os, sqlite3, sys, time
from pathlib import Path
from collections import deque

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
TAG='e2c403f1690d4074360e2d4aeb5ffd7e8c14c3a88c9367014f97f68997f5b6dd'
FIRST='7b16f4204d5108c2cea4beeef0217da9141b246d2ab521395b45042c63ef585e'
def require(ok,msg):
    if not ok: raise ValueError(msg)
def digest(data): return hashlib.sha256(data).hexdigest()
def filehash(path): return digest(path.read_bytes())
def verify_release():
    lock=ROOT/'freeze.json'
    require(lock.is_file() and filehash(lock)==TAG, 'Expected P1 Freeze e2c403f1690d4074. Copy p1_s3.py next to the ORIGINAL p1.py.')
    for name,h in json.loads(lock.read_text(encoding='utf8'))['files'].items():
        f=ROOT/name
        require(f.is_file() and filehash(f)==h,'Mismatch in '+name+'. Stop, keep runs. Do not edit freeze.json.')
try:
    verify_release()
    sys.path.insert(0,str(ROOT))
    import p1,study
except (ValueError,OSError,ImportError) as e: sys.exit('STOP: '+str(e))

RUN=p1.RUN
LIVE=p1.LIVE
DB=LIVE/'study.sqlite3'
PAUSE=ROOT/'PAUSE.txt'
LOG=RUN/'P1_S3'
NOTE=LOG/'amendment.json'
BKP=LOG/'before_S3.sqlite3'
JOURNAL=LOG/'sessions.jsonl'
NAMES=('gemini','groq')
# Conservative shared-account reservations from the development sessions.
# No development record becomes a held-out observation.
DEV={'gemini':('2026-12-31T05:45:00+00:00',35,30292)}
def local(t):return dt.datetime.fromtimestamp(t).strftime('%d/%m/%Y %H:%M:%S')
def utc(t):return dt.datetime.fromtimestamp(t,dt.timezone.utc).isoformat()
def prefix(hist,n):return digest(''.join(study.enc(r)+'\n' for r in hist[:n]).encode())
def utc_seconds(date,hour):return calendar.timegm((date.year,date.month,date.day,hour,0,0))
def pacific_midnight(day):
    # US Pacific under post-2007 rules. Works without tzdata on Windows.
    m=dt.date(day.year,3,8); n=dt.date(day.year,11,1)
    start=m+dt.timedelta(days=(6-m.weekday())%7)
    stop=n+dt.timedelta(days=(6-n.weekday())%7)
    return utc_seconds(day,7 if start<day<=stop else 8)
def pacific_window(now):
    # Do not start spending the next day's allocation until 90 seconds after reset.
    day=dt.datetime.fromtimestamp(now-90,dt.timezone.utc).date()
    if pacific_midnight(day)+90>now:day-=dt.timedelta(days=1)
    return pacific_midnight(day),pacific_midnight(day+dt.timedelta(days=1))+90

def read_sql(con):
    require(con.execute('PRAGMA quick_check').fetchone()==('ok',),'SQLite check failed.')
    require(con.execute('select freeze from meta').fetchall()==[(TAG,)],'Wrong DB freeze.')
    hist=[]
    for i,s,h in con.execute('select id,payload,checksum from events order by id'):
        require(i==len(hist)+1 and study.sha(s)==h,'Ledger checksum or ID mismatch.')
        hist.append(json.loads(s))
    return hist
def readonly(path):
    require(path.is_file() and path.stat().st_size>0,'Missing database. Keep original runs folder.')
    con=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True,timeout=2)
    try:return read_sql(con)
    finally:con.close()
def validate(hist,plan,now):
    require(len(hist)>=110 and prefix(hist,110)==FIRST,'First 110 records differ from the 70 known results. STOP. Check folder.')
    require(all(r['end']<=now+2 for r in hist),'PC clock is behind the ledger.')
    require(all(r['status'] not in ('model_mismatch','pending') for r in hist),
            'UNKNOWN or MODEL MISMATCH. No automatic resend. Inspect py p1.py status and BAT_DAU.txt.')
    by=study.index(hist)
    require(all(study.state(s,by)[0]=='generated' for s in plan[:70]),'Original 70 slots incomplete.')
    # Allow an earlier S1 launch if its prior history is consistent.
    s1=RUN/'P1_S1.json'
    if s1.exists():
        x=json.loads(s1.read_text(encoding='utf8'));n=x['prior_attempt_rows']
        require(x['base_freeze']==TAG and n<=len(hist) and digest(study.enc(hist[:n]).encode())==x['history_sha256'],'S1 history mismatch.')
    old=RUN/'P1_S2'
    if old.exists():
        prior=old/'amendment.json'
        require(prior.is_file(),'Incomplete S2 backup. Keep runs and check S2.')
        m=json.loads(prior.read_text(encoding='utf8'))
        n=m['rows_before']
        require(m['freeze']==TAG and n<=len(hist) and prefix(hist,n)==m['history_sha256'],'S2 history mismatch')
        require(filehash(old/'before_S2.sqlite3')==m['backup_sha256'],'S2 backup changed')
        require(filehash(ROOT/'p1_nhanh.py')==m['launcher_sha256'],'Keep original S2 launcher')
        if (old/'sessions.jsonl').exists():
            for line in (old/'sessions.jsonl').read_text(encoding='utf8').splitlines():
                require(json.loads(line)['rows']<=len(hist),'Older DB than S2 record.')
    if NOTE.exists():
        x=json.loads(NOTE.read_text(encoding='utf8'));n=x['rows_before']
        require(x['freeze']==TAG and x['launcher_sha256']==filehash(Path(__file__)) and
                n<=len(hist) and prefix(hist,n)==x['history_sha256'],'S3 file or prior results changed. Stop.')
        require(BKP.is_file() and filehash(BKP)==x['backup_sha256'],'S3 backup missing/modified.')
        if JOURNAL.exists():
            with JOURNAL.open(encoding='utf8') as f:
                for line in f:
                    item=json.loads(line)
                    require(item['rows']<=len(hist),'Older database than S3 log. Stop.')
    else:require(not LOG.exists(),'Incomplete prior S3 backup. Inspect runs/P1_S3 before resuming.')
    return by

def journal(action,rows,**fields):
    with JOURNAL.open('a',encoding='utf8',newline='\n') as f:
        f.write(study.enc(dict(utc=utc(time.time()),action=action,rows=rows,**fields))+'\n')
        f.flush();os.fsync(f.fileno())
def amend(db,hist,limits):
    if NOTE.exists():return
    LOG.mkdir()
    tmp=LOG/'backup.part'
    other=sqlite3.connect(tmp)
    try:
        db.db.backup(other)
        require(read_sql(other)==hist,'Backup not identical. No requests sent.')
    finally:other.close()
    tmp.replace(BKP)
    data=dict(id='P1-S3',freeze=TAG,when_utc=utc(time.time()),launcher_sha256=filehash(Path(__file__)),
              backup_sha256=filehash(BKP),rows_before=len(hist),history_sha256=prefix(hist,len(hist)),
              initial_110_sha256=FIRST,initial_limits=limits,external_reservations=DEV,
              prior_S1=(RUN/'P1_S1.json').exists(), prior_S2=(RUN/'P1_S2/amendment.json').exists(),
              original='55 calls per provider rolling 24h, Groq 175000 tokens per 24h.',
              decision='Google S2 Pacific day with 90s delay. Groq server-managed daily limits, minute pacing retained. Stop Groq on reported zero remaining daily requests or HTTP error. No auto retry or key rotation.',
              rationale='Historical requests on the PC cannot establish current organization quota. Scheduling amendment, not a change to the generation or scoring arms.',
              unchanged='Within-provider order, 19 pairs, 3 runs, A-G, IDs, prompts, temperature, output cap, input guard, spacing, minute guards, retry ceiling, scoring.',
              limitation='Provider time gaps and model alias drift may affect comparisons. Retain exact request times and report this amendment.')
    tmp=LOG/'note.part'
    tmp.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8');tmp.replace(NOTE)
def usage(hist,w,now):
    require(w=='gemini','Groq daily usage is server-managed.')
    start,expiry=pacific_window(now)
    rec=[(expiry,1,r['accounted_tokens']) for r in hist if r['provider']==w and r['api_call'] and r['end']>=start]
    stamp,n,t=DEV[w];until=dt.datetime.fromisoformat(stamp).timestamp()+86401
    if now<until:rec.append((until,n,t))
    return sorted(rec)
def daily(hist,w,now,limits,reserve):
    if w=='groq': return now
    events=usage(hist,w,now)
    count=sum(x[1] for x in events)
    ready=now
    for t,n,_ in events:
        if count<limits[w]:break
        ready=t;count-=n
    return ready
def when(s,by,hist,data,cfg,limits,now):
    w=s['provider'];m=cfg['models'][w]
    st,j,prev=study.state(s,by);require(st=='next','Closed stage')
    stage=s['stages'][j]
    prior=by.get((s['slot_id'],stage),[])
    notbefore=prior[-1].get('not_before',0) if prior else 0
    prompt=study.render(data[s['pool_id']],s['arm'],j,prev)
    n=len(prompt.encode())
    if n>cfg['input_byte_cap']:return now,False
    reserve=n+256+(cfg['token_cap'] if w=='groq' else 0)
    due=daily(hist,w,now,limits,reserve)
    # Only Gemini uses a local daily gate in S3. Reuse both original minute guards.
    wait,_=study.throttle(hist,w,paced_config(cfg,w,hist,now,limits)['models'][w],n,now)
    return max(due,now+wait,notbefore),due>now
def paced_config(cfg,w,hist,now,limits):
    # Express today's active cap in the original runner's rolling-day units.
    # Already expired Pacific-day calls in the past 24h should not count twice.
    m=dict(cfg['models'][w])
    if w=='groq':
        # Do not guess the current organization's DAILY usage from this machine's history.
        # The standard throttle still enforces all minute and spacing guards.
        m.update(day_calls=sys.maxsize,day_tokens=None)
        return dict(cfg,models={**cfg['models'],w:m})
    roll=[r for r in hist if r['provider']==w and r['api_call'] and now-r['end']<86400]
    charged=usage(hist,w,now)
    m['day_calls']=len(roll)+limits[w]-sum(r[1] for r in charged)
    return dict(cfg,models={**cfg['models'],w:m})
def queues(plan,by):
    return {w:deque((i,s) for i,s in enumerate(plan) if s['provider']==w and study.state(s,by)[0]=='next') for w in NAMES}
def view(plan,hist,limits,now,data,cfg):
    by=study.index(hist);q=queues(plan,by);done=0
    for w in NAMES:
        outcomes=[study.state(s,by)[0] for s in plan if s['provider']==w]
        g=outcomes.count('generated');f=outcomes.count('failed');done+=g+f
        budget='server quota | no local daily cap'
        if w=='gemini':
            calls=sum(i[1] for i in usage(hist,w,now))
            budget=f"local Pacific day {calls}/{limits[w]}"
        print(f"{w.upper()} | generated {g} | failed {f} | closed {g+f}/399 | {budget}")
        if q[w]:
            s=q[w][0][1];t,_=when(s,by,hist,data,cfg,limits,now)
            print('  Next:',s['slot_id'],'|',local(t) if t>now else 'READY locally')
    print('P1 COMPLETE' if done==798 else 'P1 IN PROGRESS',done,'/ 798')
    if PAUSE.exists():print('Paused by PAUSE.txt')
    return done
class ServerQuota:
    """Use the frozen Groq body and parser. Read only the documented quota fields."""
    def __init__(self):
        self.left=None
        self.tpm=None
    def __call__(self,who,model,prompt,key,cfg):
        if who=='gemini':return study.send(who,model,prompt,key,cfg)
        import providers,urllib.request
        require(who=='groq' and model['id']=='openai/gpt-oss-120b','Unexpected provider/model')
        self.left=self.tpm=None
        data=dict(model=model['id'],messages=[dict(role='user',content=prompt)],max_completion_tokens=cfg['token_cap'],
                  temperature=model['temperature'],reasoning_effort=model['reasoning'],include_reasoning=False,stream=False)
        headers={'Content-Type':'application/json','User-Agent':'Team12-P1/1.0','Authorization':'Bearer '+key}
        req=urllib.request.Request('https://api.groq.com/openai/v1/chat/completions',json.dumps(data).encode(),headers)
        with urllib.request.build_opener(providers.NoRedirect()).open(req,timeout=cfg['timeout_s']) as r:
            result=providers.parse(who,json.load(r))
            def num(field):
                value=str(r.headers.get('x-ratelimit-remaining-'+field,'')).strip()
                return int(value) if value.isascii() and value.isdigit() and len(value)<14 else None
            self.left=num('requests')
            self.tpm=num('tokens')
        if key in json.dumps(result,ensure_ascii=False):raise ValueError('Unexpected response')
        return result

def loop(a,db,hist,by,data,cfg,plan,limits,keys,clock=time.time,sleep=time.sleep,
         transport=None,record=journal,checkpoint=None):
    if transport is None:transport=ServerQuota()
    q=queues(plan,by);active=set(keys);counter={w:0 for w in active}
    lastmsg=None;lastsave=len(hist)
    while active:
        if PAUSE.exists():print('PAUSED by PAUSE.txt');return
        now=clock();due=[]
        for w in sorted(active):
            if not q[w] or counter[w]>=a.limit:
                active.remove(w);continue
            pos,s=q[w][0]
            t,daywait=when(s,by,hist,data,cfg,limits,now)
            if daywait and a.once:
                print(w,'local cap. Next check:',local(t));active.remove(w);continue
            due.append((t,pos,w,s))
        if not due:break
        ready,_,w,s=min(due)
        if ready>now:
            if ready-now>=60:
                if checkpoint and len(hist)!=lastsave:checkpoint();lastsave=len(hist)
                msg=tuple((k,round(t)) for t,_,k,_ in due)
                if msg!=lastmsg:
                    print('WAIT (PC time) | '+' | '.join(k+' '+local(t) for t,_,k,_ in due),flush=True)
                    lastmsg=msg
            wake=min(ready+0.06,now+300)
            while not PAUSE.exists():
                left=wake-clock()
                if left<=0:break
                sleep(min(5,left))
            continue
        # Recalculate on wake, and never retry a provider error in this session.
        previous=len(hist)
        stop=study.advance(s,by,hist,db,data,paced_config(cfg,w,hist,now,limits),keys[w],transport=transport,clock=clock,sleep=sleep)
        if len(hist)>previous:
            counter[w]+=hist[-1]['api_call']
            if study.state(s,by)[0]!='next':q[w].popleft()
            if checkpoint and len(hist)-lastsave>=20:
                checkpoint();lastsave=len(hist)
        if w=='groq' and not stop and len(hist)>previous and hist[-1]['api_call']:
            left=getattr(transport,'left',None);tpm=getattr(transport,'tpm',None)
            if left is not None:
                print('Groq server | remaining requests (day):',left,'| tokens (minute):',tpm if tpm is not None else 'unknown',flush=True)
            elif counter[w]==1:print('Groq daily balance not reported. HTTP 429 will pause this provider.')
            if left==0:
                record('pause',len(hist),provider=w,reason='server_daily_remaining_zero')
                print('Groq daily quota reports zero. Resume after quota is available. No retry.')
                active.discard(w)
        if stop:
            print(w,stop,flush=True);record('pause',len(hist),provider=w,reason=stop)
            if not stop.startswith('HTTP '):return
            active.remove(w)
            print('No auto-retry for',w,'Check quota/error before manually restarting.')
        else:require(len(hist)>previous,'Unexpected no progress.')
    print('New attempts:',counter)

def main():
    ap=argparse.ArgumentParser(description='P1-S3 | Local schedule only. No billing API.')
    ap.add_argument('command',nargs='?',default='status',choices=['status','run'])
    ap.add_argument('--only',choices=['gemini','groq','both'],default='both')
    ap.add_argument('--once',action='store_true',help='Exit on local daily limits instead of waiting')
    ap.add_argument('--limit',type=int,default=2000,help='Max new attempts per provider for this invocation')
    ap.add_argument('--gemini-cap',type=int,default=480)
    a=ap.parse_args()
    require(1<=a.limit<=2000 and 1<=a.gemini_cap<=480,'Check --help.')
    limits={'gemini':a.gemini_cap,'groq':'server-managed'}
    cfg,plan,tag=study.load()
    require(tag==TAG and (LIVE/'started').is_file() and DB.is_file(),'Original runs/official required. Do NOT restart or delete runs.')
    print('P1-S3 | freeze',TAG[:16],'| no live balance query | PC time',local(time.time()))
    with p1.exclusive():
        hist=readonly(DB)
        validate(hist,plan,time.time())
        data=p1.materialize()
        by=study.audit(plan,data,hist,cfg)
        print('VERIFIED: 70 original slots / 110 unchanged records. Full history audit OK.')
        done=view(plan,hist,limits,time.time(),data,cfg)
        if a.command=='status':
            print('Read-only check | API calls: 0');return
        if done==798:
            print('No more requests. Export using py p1.py export if needed.');return
        if PAUSE.exists():return
        q=queues(plan,by);chosen=[]
        for w in NAMES:
            if a.only not in ('both',w) or not q[w]:continue
            if a.once and when(q[w][0][1],by,hist,data,cfg,limits,time.time())[1]:continue
            chosen.append(w)
        if not chosen:print('No eligible provider selected now.');return
        require(sys.stdin.isatty(),'Use PowerShell directly. No piping.')
        print('LIVE HELD_OUT |',', '.join(chosen),'|','no local daily wait' if a.once else 'AUTO wait for local pacing')
        print('Groq daily quota: server-managed. Stops on HTTP errors or zero requests. No key rotation.')
        print('No billing check. Verify free-only plans and available shared quotas. Stop other usage.')
        print('Public code will be sent to selected providers. PAUSE.txt stops after in-flight request.')
        if input('Type FREE to confirm S3, free plans, sharing and quota, or Enter to cancel: ').strip()!='FREE':return
        print('Use the intended free keys for this session. Never paste a key in chat.')
        keys={w:p1.get_key(w) for w in chosen}
        db=study.Ledger(LIVE,tag)
        try:
            require(db.read()==hist,'History changed while opening. Stop.')
            amend(db,hist,limits)
            print('Verified backup:',BKP)
            journal('start',len(hist),providers=chosen,limits=limits,once=a.once,limit=a.limit,groq_identity='operator-selected, not verified' )
            n0=len(hist)
            def checkpoint():
                require(prefix(hist,110)==FIRST,'Original records changed.')
                p1.export(plan,hist,tag)
                journal('export',len(hist))
            try:
                loop(a,db,hist,by,data,cfg,plan,limits,keys,checkpoint=checkpoint)
            finally:
                keys.clear()
                updated=db.read()
                journal('stop',len(updated))
                require(prefix(updated,110)==FIRST,'Original records changed.')
                if len(updated)!=n0:p1.export(plan,updated,tag)
                if not any(r['status'] in ('pending','model_mismatch') for r in updated):
                    view(plan,updated,limits,time.time(),data,cfg)
                else:print('BLOCKED. Read BAT_DAU.txt. Do not resend.')
        finally:
            keys.clear()
            db.close()
if __name__=='__main__':
    try:main()
    except KeyboardInterrupt:sys.exit('Stopped. Inspect py p1_s3.py status before continuing.')
    except (ValueError,RuntimeError,OSError,sqlite3.Error,EOFError,getpass.GetPassWarning,KeyError,TypeError) as exc:
        sys.exit('STOP: '+str(exc))
