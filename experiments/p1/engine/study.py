"""Freeze, append-only attempt ledger, stage integrity and eligibility. Standard library only."""
import json,time,sys,hashlib,re,sqlite3,os,urllib.error,math
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
from inputs import ROOT,DESIGN,sha,read,require,rows
from p1_arms import ARM,render
from providers import send

def enc(r):return json.dumps(r,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def lines(p):return [json.loads(s) for s in p.read_text(encoding='utf8').splitlines()]
def stamp(t):return datetime.fromtimestamp(t,timezone.utc).isoformat()
def local(t):return datetime.fromtimestamp(t).strftime('%d/%m %H:%M:%S')
def code(text):
    blocks=re.findall(r'```(?:python|py)?[ \t]*\n(.*?)```',text,re.S|re.I)
    if len(blocks)==1 and blocks[0].strip():return blocks[0].strip()+'\n'

def load():
    lock=read(ROOT/'freeze.json')
    for k,h in lock['files'].items():
        p=(ROOT/k).resolve()
        require(ROOT in p.parents and p.is_file() and sha(p.read_bytes())==h,'Freeze mismatch: '+k)
    tag=sha((ROOT/'freeze.json').read_bytes())
    cfg=read(DESIGN/'settings.json')
    plan=lines(DESIGN/'plan.jsonl')
    ids=read(DESIGN/'task05_split_snapshot.json')['exploratory']
    require([r['pool_id'] for r in rows()]==ids and len(set(ids))==19,'Wrong split')
    require(len(plan)==len({s['slot_id'] for s in plan})==798,'Wrong plan')
    require(sum(len(s['stages']) for s in plan)==1254,'Wrong call count')
    ref=None
    for who,model in cfg['models'].items():
        group=[s for s in plan if s['provider']==who]
        view=[(s['block'],s['pool_id'],s['run'],s['arm']) for s in group]
        require(len(view)==399 and {(i,j,a) for _,i,j,a in view}=={(i,j,a) for i in ids for j in [1,2,3] for a in ARM},'Bad grid')
        require(all(s['model']==model['id'] and s['stages']==list(ARM[s['arm']]) for s in group),'Model or stages')
        require(ref is None or ref==view,'Different model order')
        ref=view
    return cfg,plan,tag

class Ledger:
    def __init__(self,folder,tag):
        folder.mkdir(parents=True,exist_ok=True)
        db=folder/'study.sqlite3'
        if (folder/'started').exists() and not db.exists():raise ValueError('Database missing. Stop and restore backup.')
        self.db=sqlite3.connect(db,timeout=2)
        self.db.execute('pragma synchronous=FULL')
        self.db.executescript('CREATE TABLE IF NOT EXISTS meta(freeze TEXT PRIMARY KEY); CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, payload TEXT, checksum TEXT);')
        prior=self.db.execute('select freeze from meta').fetchall()
        if prior:require(prior==[(tag,)],'Different freeze. Restore original folder.')
        else:
            require(not (folder/'started').exists(),'Missing freeze ID')
            with self.db:self.db.execute('insert into meta values(?)',(tag,))
        (folder/'started').touch()
    def read(self):
        a=[]
        for i,b,h in self.db.execute('select * from events order by id'):
            require(i==len(a)+1 and sha(b)==h,'Attempt ledger damaged.')
            a.append(json.loads(b))
        return a
    def save(self,r,index=None):
        b=enc(r)
        with self.db:
            if index is None:
                return self.db.execute('insert into events(payload,checksum) values(?,?)',(b,sha(b))).lastrowid
            self.db.execute('update events set payload=?,checksum=? where id=?',(b,sha(b),index))
    def close(self):self.db.close()

def index(records):
    by=defaultdict(list)
    for r in records:by[r['slot_id'],r['stage']].append(r)
    return by

def state(s,by):
    previous=None
    for j,stage in enumerate(s['stages']):
        attempts=by.get((s['slot_id'],stage),[])
        if not attempts or attempts[-1]['status']=='retry':
            return 'next',j,previous
        last=attempts[-1]
        if last['status'] in ('pending','model_mismatch'):
            return last['status'],j,None
        if last['status']!='ok':return 'failed',j,None
        previous=last['content']
    return 'generated',j,previous

def audit(plan,data,records,cfg):
    by=index(records)
    count=0
    for s in plan:
        prev=None
        for j,stage in enumerate(s['stages']):
            aa=by.get((s['slot_id'],stage),[])
            if not aa:break
            prompt=render(data[s['pool_id']],s['arm'],j,prev)
            for num,r in enumerate(aa,1):
                require(num==r['attempt'] and num<=cfg['max_attempts'] and r['model']==s['model'] and r['provider']==s['provider'],'Attempt mismatch')
                require(r['prompt_sha']==sha(prompt) and r['mode']=='HELD_OUT','Changed prompt or mode')
                if num<len(aa):require(r['status']=='retry','Repeated completed stage')
                require(r['status'] in ('retry','invalid','pending','ok','failed','model_mismatch') and all(r[k]==s[k] for k in s if k!='stages'),'Unexpected event')
                if r['status']=='ok' and j+1==len(s['stages']):require(code(r['content']),'No code fence')
                if 'content' in r:require(sha(r['content'])==r['response_sha'],'Corrupt response')
                if r['status']=='ok':require(r['version']==s['model'] and r['content'].strip(),'Model mismatch')
                count+=1
            if aa[-1]['status']!='ok':break
            prev=aa[-1]['content']
    require(count==len(records),'Orphan records')
    return by

def throttle(records,who,model,nbytes,now):
    # Rate planning is conservative but the server has the definitive tokenizer and counters.
    used=[r for r in records if r['provider']==who and r['api_call']]
    if not used:return 0,None
    require(now>=used[-1]['end']-2,'Computer clock moved back')
    recent=[r for r in used if now-r['end']<86400]
    budget=lambda r:r['accounted_tokens']
    reserve=nbytes+256+(2048 if who=='groq' else 0)
    if len(recent)>=model['day_calls'] or (model['day_tokens'] and sum(map(budget,recent))+reserve>model['day_tokens']):
        return 0,recent[0]['end']+86401
    wait=max(0,used[-1]['end']+model['spacing']-now)
    recent=[r for r in recent if now-r['end']<61]
    while recent and (len(recent)>=model['rpm'] or sum(map(budget,recent))+reserve>model['minute_tokens']):
        wait=max(wait,recent.pop(0)['end']+61-now)
    return wait,None

def record(s,stage,num,prompt,cfg,now):
    m=cfg['models'][s['provider']]
    reserve=((cfg['input_byte_cap']+512)*m['input']+cfg['token_cap']*m['output'])/1e6
    return dict(**{k:v for k,v in s.items() if k!='stages'},mode='HELD_OUT',stage=stage,
        time_utc=stamp(now),start=now,end=now,elapsed_ms=0,attempt=num,api_call=1,output_cap=cfg['token_cap'],
        prompt_sha=sha(prompt),prompt_bytes=len(prompt.encode()),status='pending',reserved_usd=reserve,
        price_date=cfg['price_date'],error=None,estimated_usd=None,accounted_tokens=cfg['input_byte_cap']+256+cfg['token_cap'])

def advance(s,by,history,ledger,data,cfg,key,transport=send,clock=time.time,sleep=time.sleep):
    who=s['provider'];m=cfg['models'][who]
    state0,j,prev=state(s,by)
    require(state0=='next','Stage already committed')
    stage=s['stages'][j]
    prompt=render(data[s['pool_id']],s['arm'],j,prev)
    prior=by.get((s['slot_id'],stage),[])
    num=len(prior)+1
    require(num<=cfg['max_attempts'],'Attempts exhausted')
    n=len(prompt.encode())
    stop=None
    oversized=n>cfg['input_byte_cap']
    if not oversized:
        wait,resume=throttle(history,who,m,n,clock())
        if resume:return 'DAILY LIMIT. Earliest local check: '+local(resume)
        if prior and prior[-1].get('not_before',0)>clock():return 'Retry later: '+local(prior[-1]['not_before'])
        if wait>0:sleep(wait+0.05)
        if (ROOT/'PAUSE.txt').exists():return 'PAUSED. Remove PAUSE.txt before resuming.'
    r=record(s,stage,num,prompt,cfg,clock())
    if oversized:
        r.update(status='invalid',error='input_limit',api_call=0,reserved_usd=0,accounted_tokens=0)
        ledger.save(r)
    else:
        print(f"{s['slot_id']} {stage} attempt {num}",flush=True)
        job=ledger.save(r)
        try:
            res=transport(who,m,prompt,key,cfg)
            r.update(res,response_sha=sha(res['content']))
            inp,out=res['input_tokens'],res['output_incl_reasoning']
            if None not in (inp,out) and min(inp,out)>=0:
                r.update(accounted_tokens=max(inp+out,res.get('provider_total_tokens') or 0),
                         estimated_usd=(inp*m['input']+out*m['output'])/1e6)
            if res['version']!=m['id']:
                r.update(error='model_mismatch',status='model_mismatch')
                stop='MODEL MISMATCH. Stop and review version.'
            elif res['finish']!=('stop' if who=='groq' else 'STOP') or not res['content'].strip():
                r.update(error='incomplete_response',status='invalid')
            elif j==len(s['stages'])-1 and not code(res['content']):
                r.update(error='invalid_code_block',status='invalid')
            else:r['status']='ok'
        except urllib.error.HTTPError as exc:
            c=exc.code
            retry=c in (400,401,403,404,429,500,502,503,504) and num<cfg['max_attempts']
            r.update(status='retry' if retry else 'failed',error='http_'+str(c))
            delay=str((exc.headers or {}).get('Retry-After',''))
            pause=max(65 if c==429 else 0,int(delay) if delay.isdigit() else 0)
            r['not_before']=clock()+pause
            stop='HTTP '+str(c)+' | paused. Check account/quota before resuming.'
            if pause:stop+=' Not before '+local(r['not_before'])
        except (OSError,ValueError,TypeError,KeyError,AttributeError) as exc:
            # Response may have been consumed. Do not resend.
            r.update(error=type(exc).__name__,status='pending')
            stop='UNKNOWN result. See recovery instructions. No automatic retry.'
        r['end']=clock()
        r['elapsed_ms']=round(1000*(r['end']-r['start']))
        ledger.save(r,job)
    history.append(r)
    by.setdefault((s['slot_id'],stage),[]).append(r)
    if r['status']=='invalid':print('Recorded invalid:',r['error'],'| no regeneration.')
    return stop
