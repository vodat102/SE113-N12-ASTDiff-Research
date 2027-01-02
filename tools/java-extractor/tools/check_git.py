"""Optional provenance audit against bare mirrors. Does not switch branches or execute checkout code."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json, subprocess, hashlib, sys, csv

def verify(row,folder):
    repo=folder/row['repo'].split('/')[-1]
    def git(*args):
        return subprocess.check_output(['git','--git-dir='+str(repo),*args])
    old,new,path=row['parent'],row['commit'],row['path']
    if git('rev-list','--parents','-n1',new).decode().split()!=[new,old]:
        raise ValueError('Parent mismatch '+row['id'])
    pair=[git('show',sha+':'+path) for sha in (old,new)]
    for key,b in zip(('before','after'),pair):
        if hashlib.sha256(b).hexdigest()!=row[key+'_sha256']:
            raise ValueError('Source hash mismatch')
    patch=git('diff','--no-ext-diff','--no-textconv','--no-renames','--no-color','--src-prefix=a/','--dst-prefix=b/',old,new,'--',path)
    with TemporaryDirectory() as td:
        file=Path(td)/path
        file.parent.mkdir(parents=True,exist_ok=True)
        file.write_bytes(pair[0])
        subprocess.run(['git','apply','--whitespace=nowarn','-'],input=patch,cwd=td,check=True)
        if file.read_bytes()!=pair[1]:
            raise ValueError('Patch mismatch '+row['id'])
    return [row['id'],row['repo'],old,new,'ok','ok','byte_equal']

if __name__=='__main__':
    rows=json.loads((Path(__file__).resolve().parents[1]/'real.json').read_text(encoding='utf8'))
    output=[verify(r,Path(sys.argv[1]).resolve()) for r in rows]
    with open(sys.argv[2],'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['id','repo','before','after','sole_parent','hashes','patch_replay'])
        w.writerows(output)
    print(len(output),'parent, source and patch checks OK')
