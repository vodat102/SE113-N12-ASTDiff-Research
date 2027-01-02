"""Team 12 P1-S4. Requires unchanged p1_s3.py and the original Freeze.
Python 3.10+, no installs. status = local checks only. run = live after FREE.
Connect to the selected provider before committing a model attempt. A failed
handshake never sends a prompt. Do not replay ambiguous in-flight attempts.
"""
import argparse, datetime, getpass, hashlib, http.client, json, os
from pathlib import Path
import sqlite3, ssl, sys, tempfile, time, urllib.error, urllib.parse, urllib.request
from contextlib import suppress

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
S3 = ROOT / 'p1_s3.py'
S3_HASH = 'af8fed166a3e80c185d5f519516e3d362a665551654ac2915a26f5f29c04af9f'
if sys.version_info < (3,10):
    sys.exit('STOP: Python 3.10+ required.')
if not S3.is_file() or hashlib.sha256(S3.read_bytes()).hexdigest() != S3_HASH:
    sys.exit('STOP: Keep p1_s4.py next to the unchanged p1_s3.py. Do not replace S3 or runs.')
sys.path.insert(0,str(ROOT))
import p1_s3 as old
from p1_s3 import p1, study, require, TAG, PAUSE, RUN, DB, LIVE, prefix, filehash
import providers

LOG = RUN / 'P1_S4'
NOTE = LOG / 'amendment.json'
BKP = LOG / 'before_S4.sqlite3'
JOURNAL = LOG / 'sessions.jsonl'
HOST = {'gemini':'generativelanguage.googleapis.com', 'groq':'api.groq.com'}
FLOOR = {'gemini':(240,2), 'groq':(136,3)}
DELAY = (5,10,20,30)
def event(action,rows,**fields):
    s = study.enc(dict(utc=old.utc(time.time()),action=action,rows=rows,**fields))
    with JOURNAL.open('a',encoding='utf8',newline='\n') as f:
        f.write(s+'\n')
        f.flush()
        os.fsync(f.fileno())

def verify_history(hist,plan,cfg,data):
    old.validate(hist,plan,time.time())
    by=study.audit(plan,data,hist,cfg)
    for w,(good,bad) in FLOOR.items():
        states=[study.state(s,by)[0] for s in plan if s['provider']==w]
        require(states.count('generated')>=good and states.count('failed')>=bad
                and all(v in ('generated','failed') for v in states[:good+bad]),
                'This folder predates the 381/798 checkpoint. Locate your latest runs. Do not restart.')
    require(old.NOTE.is_file(),'Missing original S3 log. Check original P1_Freeze folder.')
    if LOG.exists():
        require(NOTE.is_file() and BKP.is_file(),'S4 backup incomplete. Keep runs, inspect before restarting.')
        m=json.loads(NOTE.read_text(encoding='utf8'))
        n=m['rows_before']
        require(m['freeze']==TAG and m['launcher_sha256']==filehash(Path(__file__)) and
                m['backup_sha256']==filehash(BKP) and n<=len(hist) and prefix(hist,n)==m['history_sha256'],
                'S4 launcher, original backup or previous results changed. Keep all files.')
        if JOURNAL.exists():
            with JOURNAL.open(encoding='utf8') as f:
                for line in f:
                    require(json.loads(line)['rows']<=len(hist),'Older database than the S4 journal.')
    return by

def backup(db,hist):
    if not LOG.exists():
        # Stage both files together. An interruption cannot replace existing backups.
        temp=Path(tempfile.mkdtemp(prefix='.new_S4_',dir=RUN))
        path=temp/BKP.name
        other=sqlite3.connect(path)
        try:
            db.db.backup(other)
            require(old.read_sql(other)==hist,'Backup verification failed. No new API call.')
        finally:
            other.close()
        m=dict(id='P1-S4',freeze=TAG,utc=old.utc(time.time()),rows_before=len(hist),
               history_sha256=prefix(hist,len(hist)),backup_sha256=filehash(path),
               launcher_sha256=filehash(Path(__file__)),s3_sha256=S3_HASH,
               decision='Wait for verified provider TLS before committing an API attempt. Reuse the socket for one POST.',
               retry='Retry pre-send connection only at 5, 10, 20, then 30 seconds. Never replay ambiguous POST.',
               timing='S4 connects before starting the original attempt timer. See tls_ready.connect_ms in sessions.jsonl for handshake duration. Network waiting is separate.',
               unchanged='S3 daily schedule, order within provider, prompt, model settings, attempt cap, evaluation, previous records.')
        with (temp/NOTE.name).open('x',encoding='utf8') as f:
            json.dump(m,f,indent=2)
            f.flush()
            os.fsync(f.fileno())
        temp.rename(LOG)
    require(old.readonly(BKP)==hist[:json.loads(NOTE.read_text(encoding='utf8'))['rows_before']],
            'Backup differs from historical records.')
    print('Verified backup:',BKP,flush=True)

def connect(w,timeout=8):
    """No key or prompt is passed to this function. TLS verifies the intended API host."""
    host=HOST[w]
    proxy=urllib.request.getproxies().get('https')
    ctx=ssl.create_default_context()
    ctx.set_alpn_protocols(['http/1.1'])
    if proxy and not urllib.request.proxy_bypass(host):
        p=urllib.parse.urlsplit(proxy if '://' in proxy else 'http://'+proxy)
        require(p.scheme=='http' and p.hostname and p.username is None and p.password is None,
                'Unsupported proxy. Check network settings. No API request sent.')
        c=http.client.HTTPSConnection(p.hostname,p.port or 80,timeout=timeout,context=ctx)
        c.set_tunnel(host,443)
    else:
        c=http.client.HTTPSConnection(host,443,timeout=timeout,context=ctx)
    try:
        c.auto_open=False
        c.connect()
        return c
    except BaseException:
        with suppress(Exception):c.close()
        raise

class OnePost:
    """Submit exactly once over the already verified connection. No redirects or auto-reconnect."""
    def __init__(self,conn,w):
        self.conn=conn
        self.w=w
        self.used=False
        self.left=None
        self.tpm=None
    def __call__(self,w,model,prompt,key,cfg):
        if self.used or w!=self.w or self.conn is None or self.conn.sock is None:
            raise ValueError('Connection unavailable')
        self.used=True
        headers={'Content-Type':'application/json','User-Agent':'Team12-P1/1.0','Connection':'close'}
        if w=='gemini':
            path='/v1beta/models/'+model['id']+':generateContent'
            headers['x-goog-api-key']=key
            data=dict(contents=[{'parts':[{'text':prompt}]}],
                      generationConfig=dict(temperature=model['temperature'],maxOutputTokens=cfg['token_cap'],
                                            thinkingConfig={'thinkingLevel':model['reasoning']}))
        else:
            path='/openai/v1/chat/completions'
            headers['Authorization']='Bearer '+key
            data=dict(model=model['id'],messages=[dict(role='user',content=prompt)],max_completion_tokens=cfg['token_cap'],
                      temperature=model['temperature'],reasoning_effort=model['reasoning'],include_reasoning=False,stream=False)
        try:
            self.conn.sock.settimeout(cfg['timeout_s'])
            self.conn.request('POST',path,json.dumps(data).encode(),headers)
            with self.conn.getresponse() as r:
                if not 200<=r.status<300:
                    raise urllib.error.HTTPError('https://'+HOST[w]+path,r.status,'HTTP error',r.headers,None)
                result=providers.parse(w,json.load(r))
                if w=='groq':
                    def num(name):
                        value=str(r.headers.get('x-ratelimit-remaining-'+name,'')).strip()
                        return int(value) if value.isascii() and value.isdigit() and len(value)<14 else None
                    self.left=num('requests')
                    self.tpm=num('tokens')
        except http.client.HTTPException as exc:
            raise OSError('Interrupted reply') from exc
        if key in json.dumps(result,ensure_ascii=False):raise ValueError('Unexpected response')
        return result

def loop(a,db,hist,by,data,cfg,plan,limits,keys,checkpoint,*,clock=time.time,sleep=time.sleep,dial=connect,log=event):
    q=old.queues(plan,by)
    active=set(keys)
    count={w:0 for w in active}
    retry_at={w:0 for w in active}
    misses={w:0 for w in active}
    lastsave=len(hist)
    lastmsg=None
    def save_if_needed():
        nonlocal lastsave
        if len(hist)!=lastsave:
            checkpoint()
            lastsave=len(hist)
    while active:
        if PAUSE.exists():
            print('PAUSED by PAUSE.txt')
            return
        now=clock()
        due=[]
        for w in sorted(active):
            if not q[w] or count[w]>=a.limit:
                active.discard(w)
                continue
            pos,s=q[w][0]
            t,daywait=old.when(s,by,hist,data,cfg,limits,now)
            if daywait and a.once:
                print(w,'local cap until',old.local(t))
                active.discard(w)
                continue
            due.append((max(t,retry_at[w]),pos,w,s))
        if not due:break
        ready,_,w,s=min(due)
        if ready>now:
            if ready-now>=60:
                save_if_needed()
                msg=tuple((k,round(t)) for t,_,k,_ in due)
                if msg!=lastmsg:
                    print('WAIT (PC time) | '+' | '.join(k+' '+old.local(t) for t,_,k,_ in due),flush=True)
                    lastmsg=msg
            wake=min(ready+0.05,now+300)
            while not PAUSE.exists():
                left=wake-clock()
                if left<=0:break
                sleep(min(2,left))
            continue
        _,j,prev=study.state(s,by)
        stage=s['stages'][j]
        size=len(study.render(data[s['pool_id']],s['arm'],j,prev).encode())
        conn=None
        if size<=cfg['input_byte_cap']:
            start=clock()
            try:
                conn=dial(w)
            except (OSError,http.client.HTTPException) as exc:
                misses[w]+=1
                delay=DELAY[min(misses[w]-1,len(DELAY)-1)]
                retry_at[w]=clock()+delay
                why=type(exc).__name__
                if misses[w]<=4 or misses[w]%10==0:
                    print('WAIT NETWORK |',w,'|',why,'| no request sent | retry in',delay,'s',flush=True)
                    if isinstance(exc,ssl.SSLCertVerificationError):
                        print('Check PC time or Wi-Fi login. Certificate checks remain on.',flush=True)
                    log('network_wait',len(hist),provider=w,slot=s['slot_id'],stage=stage,misses=misses[w],reason=why)
                save_if_needed()
                continue
        try:
            if PAUSE.exists():
                print('PAUSED before API call')
                return
            if conn is not None:
                connected=clock()
                if misses[w]:
                    print('NETWORK BACK |',w,'| resuming',s['slot_id'],stage,flush=True)
                log('tls_ready',len(hist),provider=w,slot=s['slot_id'],stage=stage,
                    connect_ms=round((connected-start)*1000),misses=misses[w])
                misses[w]=0
                retry_at[w]=0
                now=clock()
                if old.when(s,by,hist,data,cfg,limits,now)[0]>now:continue
            tx=OnePost(conn,w)
            before=len(hist)
            stop=study.advance(s,by,hist,db,data,old.paced_config(cfg,w,hist,clock(),limits),
                               keys[w],transport=tx,clock=clock,sleep=sleep)
        finally:
            if conn is not None:
                with suppress(OSError):conn.close()
        if len(hist)>before:
            count[w]+=hist[-1]['api_call']
            if study.state(s,by)[0]!='next':q[w].popleft()
            if len(hist)-lastsave>=20:save_if_needed()
            if w=='groq' and not stop and tx.used:
                if tx.left is not None:
                    print('Groq server | remaining requests (day):',tx.left,'| tokens (minute):',tx.tpm,flush=True)
                if tx.left==0:
                    log('pause',len(hist),provider=w,reason='server_daily_remaining_zero')
                    print('Groq reports zero remaining requests. Check quota before resuming.')
                    active.discard(w)
        if stop:
            print(w,stop,flush=True)
            log('pause',len(hist),provider=w,reason=stop)
            if not stop.startswith('HTTP '):return
            active.discard(w)
            print('No automatic HTTP retry for',w)
        else:require(len(hist)>before,'No progress. Inspect status.')
    print('New attempts:',count)

def main():
    ap=argparse.ArgumentParser(description='P1-S4 | pre-send network wait. Local status never contacts a model.')
    ap.add_argument('command',nargs='?',default='status',choices=['status','run'])
    ap.add_argument('--only',choices=['gemini','groq','both'],default='both')
    ap.add_argument('--once',action='store_true',help='Do not wait for the local daily cap. Network waits still apply.')
    ap.add_argument('--limit',type=int,default=2000,help='Max new API attempts per provider this session')
    ap.add_argument('--gemini-cap',type=int,default=480)
    a=ap.parse_args()
    require(1<=a.limit<=2000 and 1<=a.gemini_cap<=480,'Check --help.')
    limits={'gemini':a.gemini_cap,'groq':'server-managed'}
    cfg,plan,tag=study.load()
    require(tag==TAG and (LIVE/'started').is_file() and DB.is_file(),'Keep original runs/official. Do NOT restart.')
    print('P1-S4 | freeze',TAG[:16],'| local checks | PC time',old.local(time.time()))
    with p1.exclusive():
        hist=old.readonly(DB)
        data=p1.materialize()
        by=verify_history(hist,plan,cfg,data)
        print('VERIFIED: full history audit OK |',len(hist),'records | original 110 unchanged')
        done=old.view(plan,hist,limits,time.time(),data,cfg)
        if a.command=='status':
            print('Read-only check | API calls: 0')
            return
        if done==798:
            print('Complete. If an export is missing use py p1.py export.')
            return
        if PAUSE.exists():return
        q=old.queues(plan,by)
        chosen=[w for w in old.NAMES if a.only in ('both',w) and q[w]
                and not (a.once and old.when(q[w][0][1],by,hist,data,cfg,limits,time.time())[1])]
        if not chosen:
            print('No eligible provider now. Check quota and status.')
            return
        require(sys.stdin.isatty(),'Use PowerShell directly, no pipe.')
        print('LIVE HELD_OUT |',', '.join(chosen),'| AUTO WAIT before sending only')
        print('Free-only plans, quota and permission to share public code required. No billing check.')
        print('No auto-retry on HTTP or UNKNOWN. PAUSE.txt stops after any in-flight request.')
        if input('Type FREE to confirm S4, sharing, quota and free plans, or Enter to cancel: ').strip()!='FREE':return
        keys={w:p1.get_key(w) for w in chosen}
        db=study.Ledger(LIVE,tag)
        try:
            require(db.read()==hist,'History changed. Stop.')
            backup(db,hist)
            n0=len(hist)
            base=prefix(hist,n0)
            event('start',n0,providers=chosen,limits=limits,once=a.once,limit=a.limit,history_sha256=base)
            def export(rows):
                require(len(rows)>=n0 and prefix(rows,n0)==base,'Session-start records changed. Stop.')
                p1.export(plan,rows,tag)
                event('export',len(rows))
            try:
                loop(a,db,hist,by,data,cfg,plan,limits,keys,lambda:export(hist))
            finally:
                keys.clear()
                updated=db.read()
                if len(updated)!=n0:export(updated)
                event('stop',len(updated))
                if any(r['status'] in ('pending','model_mismatch') for r in updated):
                    print('BLOCKED. Read BAT_DAU.txt. Do not resend.')
                else:old.view(plan,updated,limits,time.time(),data,cfg)
        finally:
            keys.clear()
            db.close()
if __name__=='__main__':
    try:main()
    except KeyboardInterrupt:sys.exit('Stopped. Inspect py p1_s4.py status before resuming.')
    except (ValueError,RuntimeError,OSError,sqlite3.Error,EOFError,getpass.GetPassWarning,KeyError,TypeError) as e:
        sys.exit('STOP: '+str(e))
