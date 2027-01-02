"""Syntax-only JavaParser frontend with Python P1-compatible change summaries. No target execution."""
from __future__ import annotations
import argparse
import difflib
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
JAR = ROOT / 'lib/javaparser-core-3.26.3.jar'
JAR_SHA = 'a24c4fa7799ffe0c7a9af11d4eecd757098ed4498f86067bf28b46b2bfea1833'
TYPES = {'ClassOrInterfaceDeclaration', 'EnumDeclaration', 'RecordDeclaration', 'AnnotationDeclaration'}
CALLABLE = {'MethodDeclaration', 'ConstructorDeclaration', 'CompactConstructorDeclaration'}
CONTROL = {'IfStmt', 'ConditionalExpr', 'ForStmt', 'ForEachStmt', 'WhileStmt', 'DoStmt', 'SwitchStmt',
           'SwitchExpr', 'SwitchEntry', 'CatchClause', 'TryStmt'}
HEAD = ('condition', 'compare', 'iterable', 'selector', 'labels')


def parse_files(paths):
    if hashlib.sha256(JAR.read_bytes()).hexdigest() != JAR_SHA:
        raise ValueError('Wrong JavaParser binary')
    java = shutil.which('java')
    if not java:
        raise ValueError('Java not found. Install JDK 21 and reopen PowerShell.')
    files = [str(Path(p).resolve()) for p in paths]
    if any('\n' in p or '\r' in p for p in files):
        raise ValueError('Line break in file name')
    res = subprocess.run([java, '-Xmx768m', '-Dfile.encoding=UTF-8', '-cp', str(JAR),
                          str(ROOT/'src/JavaTree.java')], input='\n'.join(files)+'\n',
                         encoding='utf8', capture_output=True, timeout=180)
    lines = res.stdout.rstrip('\n').split('\n')
    if res.returncode or len(lines) != len(files):
        raise ValueError('JavaParser launch failed. Use JDK 21. '+res.stderr[:900])
    return [json.loads(line) for line in lines]


def index(node):
    # Syntax identity ignores offsets, trivia and display strings.
    if isinstance(node, list):
        return tuple(index(x) for x in node)
    if not isinstance(node, dict):
        return node
    node['key'] = (node['k'], tuple((k,index(v)) for k,v in node['p'].items()))
    return node['key']


def walk(n):
    if isinstance(n, list):
        for x in n:
            yield from walk(x)
    elif isinstance(n, dict):
        yield n
        for v in n['p'].values():
            yield from walk(v)


def ident(n):
    if not n:
        return ''
    p = n['p']
    return p.get('identifier') or ident(p.get('name'))


def names(n):
    return {ident(x) for x in walk(n) if x['k']=='NameExpr'}


def lines(r):
    return '' if not r else 'L'+str(r[0])+('' if r[2]==r[0] else '-L'+str(r[2]))


def signature(owner, name, params):
    return owner+'.'+name+'('+','.join(p['typeText'] for p in params)+')'


class Unit:
    def __init__(self, obj, path):
        if 'error' in obj:
            raise ValueError(Path(path).name+': '+obj['error'])
        self.tree = obj['tree']
        index(self.tree)
        # JavaParser columns count UTF-16 code units. Preserve them when masking comments.
        self.source = [bytearray(s.encode('utf-16-le')) for s in
                       Path(path).read_text(encoding='utf-8-sig').split('\n')]
        for a,b,c,d in obj['comments']:
            for j in range(a-1,c):
                left = 2*(b-1) if j==a-1 else 0
                right = 2*d if j==c-1 else len(self.source[j])
                self.source[j][left:right] = b' \0'*((right-left)//2)
        self.methods, self.fields, self.params, self.owner, self.other = {}, {}, {}, {}, {}
        root = self.tree['p']
        for k,v in root.items():
            if k!='types':
                self.other[k]=index(v)
        for t in root['types']:
            self.add_type(t,'')

    def text(self,n):
        if n is None:
            return None
        if 'r' not in n:
            return n['k']
        a,b,c,d=n['r']
        parts=self.source[a-1:c]
        parts[-1]=parts[-1][:2*d]
        parts[0]=parts[0][2*(b-1):]
        return '\n'.join(x.decode('utf-16-le').rstrip() for x in parts).strip()

    def add_type(self,t,outer):
        owner = outer+ident(t)
        p = t['p']
        self.other['type '+owner] = (t['k'],tuple((k,index(v)) for k,v in p.items() if k!='members'))
        self.add_members(p.get('members',[]),owner,p.get('parameters',[]))
        for entry in p.get('entries',[]):
            if entry['p'].get('classBody'):
                self.add_members(entry['p']['classBody'],owner+'.$enum$'+ident(entry),[])

    def add_members(self,members,owner,record_params):
        rest=[]
        for m in members:
            kind, props = m['k'],m['p']
            if kind in TYPES:
                self.add_type(m,owner+'.')
            elif kind in CALLABLE:
                params = props.get('parameters',record_params)
                name = ident(m) if kind=='MethodDeclaration' else '<init>'
                sig = signature(owner,name,params)
                if sig in self.methods:
                    raise ValueError('Duplicate syntax signature '+sig)
                self.methods[sig]=m
                self.owner[sig]=owner
                self.params[sig]=params
            elif kind=='FieldDeclaration':
                for v in props['variables']:
                    key=owner+'.'+ident(v)
                    if key in self.fields:
                        raise ValueError('Duplicate field '+key)
                    init=v['p'].get('initializer')
                    if init and init['k']=='ObjectCreationExpr' and init['p'].get('anonymousClassBody'):
                        self.add_members(init['p']['anonymousClassBody'],owner+'.$field$'+ident(v),[])
                    self.fields[key]=(v,tuple((k,index(x)) for k,x in props.items() if k!='variables'),m)
            else:
                rest.append(m['key'])
        self.other['other members '+owner]=tuple(rest)

    def calls(self,sig):
        return [dict(name=ident(x),arity=len(x['p']['arguments']),line=x.get('r',[None])[0],
                     scope=self.text(x['p'].get('scope'))) for x in walk(self.methods.get(sig))
                if x['k']=='MethodCallExpr']

    def callers(self,sig):
        if sig not in self.methods or self.methods[sig]['k']!='MethodDeclaration':
            return [],[]
        name=ident(self.methods[sig])
        owner=self.owner[sig]
        def accepts(key,n):
            pars=self.params[key]
            var=bool(pars) and pars[-1]['p'].get('isVarArgs')=='true'
            return n>=len(pars)-1 if var else n==len(pars)
        candidates=[k for k in self.methods if self.owner[k]==owner and ident(self.methods[k])==name
                    and self.methods[k]['k']=='MethodDeclaration']
        hits,ambiguous=set(),set()
        for k in self.methods:
            if self.owner[k]!=owner:
                continue
            for c in self.calls(k):
                if c['name']==name and c['scope'] in (None,'this',owner.split('.')[-1]) and accepts(sig,c['arity']):
                    (ambiguous if sum(accepts(t,c['arity']) for t in candidates)>1 else hits).add(k)
        return sorted(hits),sorted(ambiguous)

    def slice(self,sig,used):
        params=[ident(p) for p in self.params.get(sig,[])]
        deps={}
        for x in walk(self.methods.get(sig)):
            p=x['p']
            if x['k']=='VariableDeclarator' and p.get('initializer'):
                deps.setdefault(ident(x),set()).update(names(p['initializer']))
            if x['k']=='AssignExpr' and p['target']['k']=='NameExpr':
                deps.setdefault(ident(p['target']),set()).update(names(p['value']))
        reached=set(used)
        todo=list(used)
        while todo:
            new=deps.get(todo.pop(),set())-reached
            reached.update(new)
            todo.extend(new)
        return dict(params=[p for p in params if p in reached],via=sorted((reached & deps.keys())-set(params)))


class Diff:
    def __init__(self,left,right):
        self.units=(left,right)
        self.edits=[]
        self.used=[set(),set()]
        self.sig=None

    def emit(self,a,b,role,stack,subtype=None):
        n=b or a
        kind=subtype or n['k']
        tag='INSERTED' if a is None else 'DELETED' if b is None else 'MODIFIED'
        rec=dict(op=tag,kind=kind,function=self.sig,path=' > '.join(
            [self.sig or '<file>']+[v[2] for v in stack]+[role]),details=[],elif_=False)
        for i,(u,x,side) in enumerate(zip(self.units,(a,b),('before','after'))):
            op=kind=='Operator'
            loc=x.get('opRange',x.get('r')) if op else x.get('r') if x else None
            rec[side+'_lines']=lines(loc)
            rec[side+'_range']=loc
            rec[side+'_src']=x['op'] if op else u.text(x)
            guards=[]
            if x:
                self.used[i].update(names(x))
                # Only direct context is reported. This is an over-approximation of data flow.
                for parent in reversed(stack):
                    container=parent[i]
                    if container['k'].endswith('Expr') and container['k']!='NameExpr':
                        self.used[i].update(names(container))
                        break
                    if container['k'].endswith('Stmt'):
                        break
                for pair in stack:
                    h=pair[i]
                    if h['k'] in CONTROL:
                        for f in HEAD:
                            node=h['p'].get(f)
                            if node:
                                self.used[i].update(names(node))
                                guards.append(', '.join(u.text(z) for z in node) if isinstance(node,list) else u.text(node))
            rec[side+'_guards']=guards
        if tag=='MODIFIED':
            rec['details']=[kind+': '+str(rec['before_src'])[:100]+' -> '+str(rec['after_src'])[:100]]
        self.edits.append(rec)

    def nodes(self,a,b,role,stack):
        if (a and b and a['key']==b['key']) or (a is None and b is None):
            return
        if a is None or b is None or a['k']!=b['k']:
            self.emit(a,b,role,stack)
            return
        pa,pb=a['p'],b['p']
        # A left-associative chain grew by one operand, e.g. (a && b) && c.
        # Keep the entire original subtree as an anchor, avoiding a cascade of edits.
        if a['k']=='BinaryExpr' and pa['left']['key']==b['key']:
            self.emit(a,b,role,stack,'ExpressionShortened')
            return
        if b['k']=='BinaryExpr' and pb['left']['key']==a['key']:
            self.emit(a,b,role,stack,'ExpressionExtended')
            return
        if a.get('op')!=b.get('op'):
            self.emit(a,b,role,stack,'Operator')
        nested=stack+[(a,b,role)]
        for name,x in pa.items():
            y=pb[name]
            if x==y or (name=='operator' and 'op' in a):
                continue
            if isinstance(x,list) or isinstance(y,list):
                xs,ys=x or [],y or []
                if x is None or y is None:
                    self.emit(a,b,role,stack)
                    return
                if name in ('arguments','parameters','typeArguments','typeParameters') and len(xs)==len(ys):
                    for z,(old,new) in enumerate(zip(xs,ys)):
                        self.nodes(old,new,name+'['+str(z)+']',nested)
                    continue
                seq=difflib.SequenceMatcher(None,[t['key'] for t in xs],[t['key'] for t in ys],autojunk=False)
                for what,i,j,l,r in seq.get_opcodes():
                    if what=='equal':
                        continue
                    for z in range(max(j-i,r-l)):
                        left=xs[i+z] if i+z<j else None
                        right=ys[l+z] if l+z<r else None
                        self.nodes(left,right,name+'['+str((l if right else i)+z)+']',nested)
            elif isinstance(x,dict) or isinstance(y,dict):
                self.nodes(x,y,name,nested)
            else:
                self.emit(a,b,role,stack)
                return

    def run(self):
        l,r=self.units
        changes=[];slices={};callers={};meta={};globals_=[]
        for key in sorted(l.fields.keys()|r.fields.keys()):
            a,aa,af=l.fields.get(key,(None,None,None))
            b,bb,bf=r.fields.get(key,(None,None,None))
            if a is None or b is None or aa!=bb or a['key']!=b['key']:
                globals_.append(key)
                if aa!=bb and a and b:
                    self.emit(af,bf,key,[],'FieldHeader')
                else:
                    self.nodes(a,b,key,[])
        for sig in sorted(l.methods.keys()|r.methods.keys()):
            a,b=l.methods.get(sig),r.methods.get(sig)
            if a and b and a['key']==b['key']:
                continue
            self.sig=sig
            changes.append(sig)
            self.used=[set(),set()]
            start=len(self.edits)
            self.nodes(a,b,'method',[])
            if len(self.edits)==start:
                self.emit(a,b,'method',[])
            info=dict(operation='MODIFIED' if a and b else 'INSERTED' if b else 'DELETED')
            for i,(u,n,side) in enumerate(zip(self.units,(a,b),('before','after'))):
                if not n:
                    info[side]=None
                    continue
                params=[dict(name=ident(p),type=p['typeText']) for p in u.params[sig]]
                active,ambiguous=u.callers(sig)
                info[side]=dict(range=n.get('r'),parameters=params,calls=u.calls(sig),callers=active,
                    ambiguous_callers=ambiguous,operators=[x['op'] for x in walk(n) if 'op' in x],
                    input_slice=u.slice(sig,self.used[i]))
            primary=info['after'] or info['before']
            callers[sig]=primary['callers']
            slices[sig]=primary['input_slice']
            meta[sig]=info
        outside=sorted(k for k in l.other.keys()|r.other.keys() if l.other.get(k)!=r.other.get(k))
        return dict(changed_functions=changes,changed_globals=globals_,input_slice=slices,callers=callers,
                    edits=self.edits,methods=meta,other_changes=outside,language='java',
                    parser='javaparser-core 3.26.3',schema_version='1.0')


def compare(before,after,objects=None):
    a,b = objects if objects is not None else parse_files([before,after])
    return Diff(Unit(a,before),Unit(b,after)).run()


def render(result):
    out=['### ΔAST']
    for e in result['edits']:
        out.append(f"[{e['op']} {e['kind']}] {e['path']} | {e['before_lines']} -> {e['after_lines']}")
        for side,sign in [('before','-'),('after','+')]:
            if e[side+'_src'] is not None:
                out.append('  '+sign+' '+e[side+'_src'])
    for k,v in result['input_slice'].items():
        out.append(f"{k} | parameters: {v['params']} | via: {v['via']} | callers: {result['callers'][k]}")
    if result['other_changes']:
        out.append('Other file changes: '+', '.join(result['other_changes']))
    return '\n'.join(out)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('before',type=Path)
    ap.add_argument('after',type=Path)
    ap.add_argument('--json',type=Path)
    args=ap.parse_args()
    try:
        if args.json and args.json.resolve() in (args.before.resolve(),args.after.resolve()):
            raise ValueError('Output would overwrite an input')
        result=compare(args.before,args.after)
        if args.json:
            args.json.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        if hasattr(sys.stdout,'reconfigure') and not sys.stdout.isatty():
            sys.stdout.reconfigure(encoding='utf8')
        print(render(result))
    except (OSError,ValueError,RecursionError,subprocess.SubprocessError) as error:
        sys.exit('Extraction failed: '+str(error))
