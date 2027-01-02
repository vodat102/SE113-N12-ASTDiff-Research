import json,zipfile
from inputs import sha,require
from study import audit,state

def unpack(path,plan,tag,data,cfg,final=True):
    with zipfile.ZipFile(path) as z:
        require(sorted(z.namelist())==['metadata.json','records.jsonl'] and sum(i.file_size for i in z.infolist())<128*1024*1024,'Unexpected ZIP')
        meta=json.loads(z.read('metadata.json'))
        b=z.read('records.jsonl')
    require(meta['mode']=='HELD_OUT' and meta['freeze_sha256']==tag and meta['records_sha256']==sha(b),'Wrong or damaged bundle')
    records=[json.loads(l) for l in b.split(b'\n') if l]
    require(len(records)==meta['attempt_rows']>0,'Wrong count')
    by=audit(plan,data,records,cfg)
    closed=all(state(s,by)[0] in ('generated','failed') for s in plan)
    require(closed==meta['complete'] and (not final or closed),'Not final')
    return records,by
