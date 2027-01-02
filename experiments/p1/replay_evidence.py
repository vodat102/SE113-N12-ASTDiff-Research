"""Validate aggregate evidence without model access, original responses or generated code."""
import csv, hashlib, json, statistics as stats, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
E = ROOT / 'evidence'

def read(name):
    with (E/name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def index(rows, key):
    out = {r[key]:r for r in rows}
    assert len(out)==len(rows), key
    return out

def check():
    freeze = (ROOT/'freeze.json').read_bytes()
    assert hashlib.sha256(freeze).hexdigest()=='e2c403f1690d4074360e2d4aeb5ffd7e8c14c3a88c9367014f97f68997f5b6dd'
    for path, digest in json.loads(freeze)['files'].items():
        item=ROOT/path
        if path=='design/templates.json' and not item.exists():
            continue
        assert hashlib.sha256(item.read_bytes()).hexdigest()==digest, path
    labels=index(read('suite_labels.csv'),'slot_id')
    cases=index(read('case_counts.csv'),'slot_id')
    assert len(labels)==798 and cases.keys()==labels.keys()
    assert all(cases[k]['after_cases']==r['n_cases_after'] for k,r in labels.items())
    grouped=defaultdict(list)
    for r in read('paired_cases.csv'):
        sid=r['slot_id']
        assert sid in labels and int(r['case_index'])==1+len(grouped[sid])
        assert r['before'] in ('pass','fail','error') and r['after'] in ('pass','fail','error')
        assert int(r['strict_hit'])==int(r['before']=='fail' and r['after']=='pass')
        grouped[sid].append(r)
    for sid,label in labels.items():
        rows=grouped[sid]
        assert len(rows)==int(cases[sid]['matched'])
        if not rows:
            assert label['outcome']=='OTHER' and label['any_hit']=='NA'
            continue
        n=sum(int(r['strict_hit']) for r in rows)
        assert len(rows)==int(label['n_cases_after'])
        assert n==int(label['n_strict_hits']) and int(n>0)==int(label['any_hit'])
        if any(r['after']!='pass' for r in rows): outcome='BROKEN'
        elif n: outcome='DETECT'
        elif all(r['before']=='pass' for r in rows): outcome='NEUTRAL'
        else: outcome='OTHER'
        assert label['outcome']==outcome, sid
    pairs=read('project_counts.csv')
    assert len(pairs)==len({(x['provider'],x['project']) for x in pairs})==38
    for x in pairs:
        for a in 'ABCDEFG':
            subset=[v for k,v in labels.items() if k.startswith(x['provider']+'-') and v['project']==x['project'] and v['arm']==a]
            assert len(subset)==3 and sum(r['outcome']=='DETECT' for r in subset)==int(x[a])
    p0=index(read('p0_labels.csv'),'slot_id')
    assert len(p0)==315 and all(x['n_cases_after']=='3' and x['size_ok']=='1' for x in p0.values())
    for a,d,b,neu,hit in zip('ABCDEFG',[28,33,35,32,42,42,41],[0,5,4,6,3,3,3],[17,7,6,7,0,0,1],[28,34,35,33,42,42,43]):
        rows=[r for r in p0.values() if r['arm']==a]
        assert len(rows)==45 and (d,b,neu)==tuple(sum(x['outcome']==k for x in rows) for k in ['DETECT','BROKEN','NEUTRAL'])
        assert sum(int(x['any_hit']) for x in rows)==hit
    usage=read('stage_usage.csv')
    byslot=defaultdict(list)
    totals=defaultdict(Counter)
    keys=set()
    for r in usage:
        slot=r['slot_id']
        key=(slot,r['stage'],r['attempt'])
        assert slot in labels and key not in keys
        keys.add(key)
        byslot[slot].append(r)
        bucket=totals[slot.split('-')[0],labels[slot]['arm'],r['stage']]
        if r['api_call']=='0':
            bucket['local_blocks']+=1
            continue
        assert r['api_call']=='1'
        bucket['api_attempts']+=1
        assert bool(r['input_tokens'])==bool(r['output_incl_reasoning'])
        if r['input_tokens']:
            bucket['known']+=1
            for field in ('input_tokens','output_incl_reasoning'):
                bucket[field]+=int(r[field])
                bucket['total_known_tokens']+=int(r[field])
        else:
            bucket['missing']+=1
    assert len(usage)==1254 and byslot.keys()==labels.keys()
    assert len(totals)==len(read('tokens.csv'))==22
    for x in read('tokens.csv'):
        bucket=totals[x['provider'],x['arm'],x['stage']]
        for key in ('api_attempts','known','missing','local_blocks','input_tokens','output_incl_reasoning','total_known_tokens'):
            assert int(x[key])==bucket[key],(x,key)
    assert sum(t['missing'] for t in totals.values())==8
    assert sum(t['api_attempts'] for t in totals.values())==1249
    digests=json.loads((ROOT/'template_digests.json').read_text())
    temp=read('prompt_sizes.csv')
    assert len(temp)==len({(x['id'],x['arm'],x['stage']) for x in temp})==209
    for row in temp:
        assert row['template_sha256']==digests[row['id']][row['arm']+'_'+row['stage']]
    lens={(x['id'],x['arm']):int(x['static_bytes']) for x in temp if x['stage']=='direct'}
    diff=lambda a,b:[lens[k,a]-lens[k,b] for k in digests]
    assert [stats.median(diff(a,b)) for a,b in ['BA','CA','CB']]==[399,518,71]
    assert sum(x>0 for x in diff('C','B'))==11
    witness=read('witness_summary.csv')
    assert len(witness)==38 and {r['id'] for r in witness}==set(digests)
    for k in digests:
        assert sorted((x['before'],x['after'],x['strict_hit']) for x in witness if x['id']==k)==[('fail','pass','1'),('pass','pass','0')]
    output={}
    for provider in ['gemini','groq']:
        ids=[slot for slot in labels if slot.startswith(provider+'-')]
        assert len(ids)==399
        paired=sum(int(cases[k]['matched']) for k in ids)
        after=sum(int(cases[k]['after_cases']) for k in ids if cases[k]['after_cases']!='NA')
        assert (paired,after)=={'gemini':(1185,1185),'groq':(1192,1207)}[provider]
        def eligible(slot):
            u=byslot[slot]
            return (cases[slot]['generation']=='ok' and len(u)==2 and
                    {x['stage'] for x in u}==({'rationale','guided'} if slot.endswith('-D') else {'draft','review'})
                    and all(x['api_call']=='1' and x['attempt']=='1' and x['input_tokens'] and x['output_incl_reasoning'] for x in u))
        pairs=[(k,k[:-1]+'G') for k in ids if k.endswith('-D')]
        assert len(pairs)==57
        kept=[(d,g) for d,g in pairs if eligible(d) and eligible(g)]
        entry=dict(pairs=len(kept),projects=len({labels[d]['project'] for d,g in kept}),matched_cases=paired,after_cases=after)
        for a,i in [('D',0),('G',1)]:
            sel=[b[i] for b in kept]
            entry[a+'_detect']=sum(labels[k]['outcome']=='DETECT' for k in sel)
            entry[a+'_tokens']=sum(int(r['input_tokens'])+int(r['output_incl_reasoning']) for k in sel for r in byslot[k])
        entry['D_only']=sum(labels[d]['outcome']=='DETECT' and labels[g]['outcome']!='DETECT' for d,g in kept)
        entry['G_only']=sum(labels[g]['outcome']=='DETECT' and labels[d]['outcome']!='DETECT' for d,g in kept)
        output[provider]=entry
    return output

if __name__=='__main__':
    if not __debug__: raise SystemExit('Run without -O')
    values=check()
    if '--show' not in sys.argv:
        assert values==json.loads((E/'two_call_subset.json').read_text())
    print(json.dumps(values,indent=2))
