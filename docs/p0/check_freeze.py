"""Offline consistency check for the r2 files and plan. No model calls or execution of generated tests."""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

def check(root):
    root = root.resolve()
    doc = (root / 'docs/p0/freeze.md').read_text(encoding='utf-8')
    expected = re.findall(r'^\| `([^`]+)` \| `([a-f0-9]{64})` \|', doc, re.M)
    errors = []
    if len(expected) != 22 or len(dict(expected)) != 22:
        errors.append('Expected 22 distinct r2 file entries in freeze.md.')
    good = 0
    for name, wanted in expected:
        path = (root / name).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            errors.append('MISSING ' + name)
            continue
        digest = hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
        if digest == wanted:
            good += 1
        else:
            errors.append('DIFFERENT ' + name + ' ' + digest)
    print(f'SHA-256 LF: {good}/{len(expected)}')
    docs = re.findall(r'^- `(docs/p0/[a-z_]+[.]md)` → `([a-f0-9]{64})`', doc, re.M)
    docs_ok = 0
    if {name for name, _ in docs} != {'docs/p0/protocol.md','docs/p0/handshake.md','docs/p0/failure_rubric.md'} or len(docs)!=3:
        errors.append('Expected the three r2 protocol files.')
    for name,wanted in docs:
        p = root / name
        if p.is_file() and hashlib.sha256(p.read_bytes().replace(b'\r\n', b'\n')).hexdigest()==wanted:
            docs_ok += 1
        else:
            errors.append('CHECK ' + name)
    print(f'Protocol files: {docs_ok}/3')
    def rows(name):
        return [json.loads(line) for line in (root / 'experiments/p0' / name).read_text(encoding='utf-8').splitlines() if line.strip()]
    plan = rows('plan.jsonl')
    inputs = rows('extraction/llm_inputs.jsonl')
    ids = {p['id'] for p in inputs}
    if len(ids) != 15 or len(inputs) != 15:
        errors.append('Expected 15 unique inputs.')
    keys = set('id entry before_code after_code line_diff delta_ast'.split())
    for pair in inputs:
        if set(pair) != keys or not all(isinstance(v, str) and v.strip() for v in pair.values()):
            errors.append('Input schema: ' + pair['id'])
        elif any(pid in v for k,v in pair.items() if k != 'id' for pid in ids):
            errors.append('Pair ID exposed in ' + pair['id'])
    target = {(r,p,a) for r in (1,2,3) for p in ids for a in 'ABCDEFG'}
    if len(plan)!=315 or len({s['slot_id'] for s in plan})!=315 or {(s['run'],s['pair'],s['arm']) for s in plan}!=target:
        errors.append('Invalid run/pair/arm grid or slot IDs.')
    if sorted(s['order'] for s in plan) != list(range(1,316)):
        errors.append('Invalid slot order.')
    owners = {}
    for s in plan:
        rid = s['rationale_id']
        if s['requested_cases'] != 3 or bool(rid) != (s['arm'] in 'EFG'):
            errors.append('Case count or rationale assignment: ' + s['slot_id'])
        if rid:
            key = (s['run'],s['pair'])
            if owners.setdefault(key,rid)!=rid:
                errors.append('Rationale not shared within run/pair.')
    if len(owners)!=45 or len(set(owners.values()))!=45:
        errors.append('Expected 45 unique rationale IDs.')
    print(f'Plan: {len(plan)} slots, {len(ids)} pairs, {len(owners)} rationale groups.')
    base = (root/'tv4_pipeline/src/prompts/p0/test_base.txt').read_text(encoding='utf-8')
    if 'if a change is described' in base.lower():
        errors.append('Old prompt instruction found.')
    for msg in errors:
        print(msg)
    print('File and schedule check only. Review the freeze record, human approvals and dry run separately.')
    return int(bool(errors))

if __name__ == '__main__':
    try:
        sys.exit(check(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2]))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        sys.exit(f'Check incomplete: {exc}')
