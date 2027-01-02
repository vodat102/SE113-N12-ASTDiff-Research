"""Recompute reviewed RQ3 counts from the de-identified screening and decision register."""
from pathlib import Path
import csv, json, hashlib

root = Path(__file__).resolve().parent
def read(name):
    with (root / 'evidence' / name).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))

def counts(rows):
    repeated = [r for r in rows if r['repeat']=='Y']
    return dict(conflicts=len(rows), repeated=len(repeated),
                percent=round(100*len(repeated)/len(rows),1) if rows else None,
                slots=len({r['slot'] for r in rows}),
                slots_with_repeat=len({r['slot'] for r in repeated}))

def result():
    assert hashlib.sha256((root/'freeze.json').read_bytes()).hexdigest()=='e2c403f1690d4074360e2d4aeb5ffd7e8c14c3a88c9367014f97f68997f5b6dd'
    suites={r['slot_id']:r for r in read('suite_labels.csv')}
    rows=read('rq3_register.csv')
    assert len(suites)==798 and len(rows)==len({r['id'] for r in rows})==2261
    assert all(r['slot'] in suites and r['slot'][-1] in 'DEF' and r['slot']==r['id'].split('#')[0] for r in rows)
    assert [sum(r['group']==str(n) for r in rows) for n in range(1,5)]==[69,8,32,6]
    assert sum(bool(r['author_label']) and r['group']!='0' for r in rows)==115
    audit, = [r for r in rows if r['audit']=='uuid']
    assert audit['id']=='groq-H16-r2-D#10' and audit['group']=='0'
    assert (audit['screen'],audit['screen_rep'])==('M','U')
    assert (audit['author_label'],audit['repeat'])==('M','Y')
    assert (audit['mode'],audit['assert_line'])==('reached','25')
    assert sum(bool(r['author_label']) for r in rows)==116
    assert all(r['group']=='0' or r['author_label'] for r in rows)
    res={}
    for name in ('gemini','groq'):
        data=[r for r in rows if r['slot'].startswith(name+'-') and r['group']!='4']
        initial=[r for r in data if r['group']=='1']
        extended=[r for r in data if r['audit']=='uuid']
        eligible=[r for r in data if r['author_label']=='M' and r['repeat'] in ('Y','N')]
        assert len({r['claim_key'] for r in eligible})==len(eligible)
        assert all(r['claim_key'] and r['assert_line'] and r['mode'] in ('source','reached') for r in eligible)
        assert all(r['mode']!='source' or r['repeat']=='Y' for r in eligible)
        assert all(suites[r['slot']]['outcome']=='BROKEN' for r in eligible if r['repeat']=='Y')
        alt=initial+extended
        assert {r['id'] for r in alt}=={r['id'] for r in eligible}
        qc={}
        for group in sorted({r['stratum'] for r in data if r['group']=='3'}):
            sample=[r for r in data if r['group']=='3' and r['stratum']==group]
            assert len(sample)==4
            qc[group]={'n':len(sample),'label_changes':sum(r['author_label']!=r['screen'] for r in sample)}
        res[name]=dict(screen_rows=len(data),screen_unknown=sum(r['screen']=='?' for r in data),
            screen_conflicts=sum(r['screen']=='M' for r in data),
            screen_unlinked_conflicts=sum(r['screen']=='M' and r['screen_rep']=='U' for r in data),
            initial_linked=counts(initial),reviewed=counts(eligible),
            initial_reached=counts([r for r in initial if r['mode']=='reached']),
            reached=counts([r for r in eligible if r['mode']=='reached']),
            source_only=counts([r for r in eligible if r['mode']=='source']),
            with_uuid_check=counts(alt),strata=qc,
            original_row_label_changes=sum(r['group'] in ('1','2','3') and r['screen']!=r['author_label'] for r in data))
    return res

if __name__=='__main__':
    if not __debug__: raise SystemExit('Run without -O so that checks are enabled.')
    summary=result()
    assert summary==json.loads((root/'evidence/rq3_summary.json').read_text(encoding='utf8'))
    for name,m in summary.items():
        print(name, 'reviewed',m['reviewed'],'reached',m['reached'])
    print('RQ3 register and counts match. No network, no model calls.')
