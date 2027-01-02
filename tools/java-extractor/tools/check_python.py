"""Optional check against the existing Python extractor. Requires jsonschema."""
import importlib.util,sys,hashlib,json
from pathlib import Path
from jsonschema import Draft202012Validator
root=Path(__file__).resolve().parents[1]
check=Draft202012Validator(json.loads((root/'schema.json').read_text(encoding='utf8'))).validate
p=Path(sys.argv[1])
d=Path(sys.argv[2])
out=Path(sys.argv[3])
out.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('delta_ast',p)
lib=importlib.util.module_from_spec(spec)
spec.loader.exec_module(lib)
codes=[]
for line in d.read_text(encoding='utf8').splitlines():
    r=json.loads(line)
    v=lib.to_json(lib.extract(r['before_code'],r['after_code']))
    check(v)
    codes.append(r['id'])
    if r['id'].startswith('P01_'):
        (out/'checkout_python.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
assert len(set(codes))==15
(out/'python_check.json').write_text(json.dumps(dict(input_sha256=hashlib.sha256(d.read_bytes()).hexdigest(),
    python_extractor_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),validated=codes),indent=2)+'\n',encoding='utf8')
print('Schema verified on',len(codes),'Python objects')
