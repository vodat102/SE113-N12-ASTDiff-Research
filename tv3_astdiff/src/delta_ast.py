"""Syntax-Guided Change Slicing (ΔAST extraction) for Python code pairs.

Given a Before and an After version of a module, emit ONLY the AST nodes that
were inserted, deleted or modified, each with its control-flow context, the
fine-grained expression edit, and the input parameters that flow into it.
Comments, docstrings and formatting never appear in the slice because they
are not part of the AST (docstrings are stripped explicitly).

Algorithm (stdlib only: ast + difflib):
  1. Parse both versions; strip docstrings.
  2. Block diff: align statement lists with difflib.SequenceMatcher over
     position-free node signatures (ast.dump). Equal runs are dropped.
  3. In replaced runs, pair nodes of the same type (functions/classes by
     name, compound statements by header similarity, simple statements by
     source similarity). Paired compound nodes: compare headers (if-condition,
     loop header, signature) and recurse into body / orelse / handlers.
     Unpaired nodes become INSERTED / DELETED.
  4. Wrap detection: a deleted statement that re-appears unchanged inside an
     inserted compound node is reported as "wrapped" instead of deleted.
  5. Expression diff on modified nodes: operator, constant, identifier,
     added/removed operands or elements.
  6. Input slice: names used by each edit are resolved, through local
     assignments (def-use), to the enclosing function's parameters.
  7. Callers: functions whose body calls a changed function.

Usage:
  python3 src/delta_ast.py BEFORE.py AFTER.py [--json OUT.json] [--name ID]
"""
import argparse
import ast
import difflib
import json
import sys

BLOCK_FIELDS = ("body", "orelse", "finalbody", "handlers")
SKIP_HEADER = set(BLOCK_FIELDS) | {"type_comment"}
SYM = {
    ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=", ast.Eq: "==",
    ast.NotEq: "!=", ast.In: "in", ast.NotIn: "not in", ast.Is: "is",
    ast.IsNot: "is not", ast.Add: "+", ast.Sub: "-", ast.Mult: "*",
    ast.Div: "/", ast.FloorDiv: "//", ast.Mod: "%", ast.Pow: "**",
    ast.And: "and", ast.Or: "or", ast.Not: "not", ast.USub: "-",
    ast.UAdd: "+", ast.Invert: "~", ast.BitAnd: "&", ast.BitOr: "|",
    ast.BitXor: "^", ast.LShift: "<<", ast.RShift: ">>", ast.MatMult: "@",
}
OPERATOR_TYPES = (ast.operator, ast.cmpop, ast.boolop, ast.unaryop)
MAX_SHOWN_LINES = 12


# --------------------------------------------------------------- helpers
def sig(node):
    return ast.dump(node, include_attributes=False)


def src(node):
    try:
        return ast.unparse(node)
    except Exception:
        return type(node).__name__


def one_line(node, limit=90):
    s = " ".join(src(node).split())
    return s if len(s) <= limit else s[: limit - 3] + "..."


def sym(op):
    return SYM.get(type(op), type(op).__name__)


def similarity(a, b):
    return difflib.SequenceMatcher(None, src(a), src(b), autojunk=False).ratio()


def is_compound(node):
    return isinstance(node, ast.stmt) and any(
        isinstance(getattr(node, f, None), list) and getattr(node, f)
        and isinstance(getattr(node, f)[0], (ast.stmt, ast.excepthandler))
        for f in BLOCK_FIELDS) or isinstance(
        node, (ast.If, ast.For, ast.While, ast.With, ast.Try,
               ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))


def header_sig(node):
    parts = [type(node).__name__]
    for f in node._fields:
        if f in SKIP_HEADER:
            continue
        v = getattr(node, f)
        if isinstance(v, ast.AST):
            parts.append(f + "=" + sig(v))
        elif isinstance(v, list):
            parts.append(f + "=" + repr([sig(x) if isinstance(x, ast.AST) else x for x in v]))
        else:
            parts.append(f + "=" + repr(v))
    return "|".join(parts)


def header_text(node, elif_=False):
    if isinstance(node, ast.If):
        return ("elif " if elif_ else "if ") + one_line(node.test)
    if isinstance(node, ast.While):
        return "while " + one_line(node.test)
    if isinstance(node, (ast.For, ast.AsyncFor)):
        return f"for {one_line(node.target)} in {one_line(node.iter)}"
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return f"def {node.name}({src(node.args)})"
    if isinstance(node, ast.ClassDef):
        return f"class {node.name}"
    if isinstance(node, ast.With):
        return "with " + ", ".join(one_line(i) for i in node.items)
    if isinstance(node, ast.Try):
        return "try"
    if isinstance(node, ast.ExceptHandler):
        return "except " + (one_line(node.type) if node.type else "")
    return type(node).__name__


def kind_name(node, elif_=False):
    if isinstance(node, ast.If):
        return "Elif-Branch" if elif_ else "If-Branch"
    if isinstance(node, (ast.For, ast.While, ast.AsyncFor)):
        return "Loop"
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return "Function"
    return {ast.Return: "Return", ast.Assign: "Assign", ast.AugAssign: "AugAssign",
            ast.Raise: "Raise", ast.Expr: "Call/Expr", ast.Import: "Import",
            ast.ImportFrom: "Import", ast.ClassDef: "Class"}.get(type(node), type(node).__name__)


def header_kind(node):
    if isinstance(node, (ast.If, ast.While)):
        return "If-Condition" if isinstance(node, ast.If) else "Loop-Condition"
    if isinstance(node, (ast.For, ast.AsyncFor)):
        return "Loop-Header"
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return "Function-Signature"
    return type(node).__name__ + "-Header"


def strip_docstrings(tree):
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) \
                    and isinstance(b[0].value.value, str):
                node.body = b[1:] or [ast.Pass()]
    return tree


def stmt_lines(node):
    s, e = getattr(node, "lineno", None), getattr(node, "end_lineno", None)
    if s is None:
        return ""
    return f"L{s}" if s == e else f"L{s}-L{e}"


def names_in(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}


def header_nodes(node):
    """Sub-trees forming the header of a compound node (for name analysis)."""
    out = []
    for f in node._fields:
        if f in SKIP_HEADER:
            continue
        v = getattr(node, f)
        if isinstance(v, ast.AST):
            out.append(v)
        elif isinstance(v, list):
            out += [x for x in v if isinstance(x, ast.AST)]
    return out


# --------------------------------------------------------------- expression diff
def expr_diff(a, b, out, ctx):
    if sig(a) == sig(b):
        return
    if type(a) is not type(b):
        if isinstance(a, OPERATOR_TYPES) and isinstance(b, OPERATOR_TYPES):
            out.append(f"operator `{sym(a)}` → `{sym(b)}` in `{one_line(ctx)}`")
        else:
            out.append(f"`{one_line(a)}` → `{one_line(b)}`")
        return
    if isinstance(a, ast.Constant):
        out.append(f"constant {a.value!r} → {b.value!r} in `{one_line(ctx)}`")
        return
    if isinstance(a, ast.Name):
        out.append(f"identifier `{a.id}` → `{b.id}`")
        return
    if isinstance(a, ast.Attribute) and a.attr != b.attr:
        out.append(f"attribute `{one_line(a)}` → `{one_line(b)}`")
        return
    new_ctx = b if isinstance(b, ast.expr) else ctx
    for f in a._fields:
        va, vb = getattr(a, f, None), getattr(b, f, None)
        if isinstance(va, ast.AST) and isinstance(vb, ast.AST):
            expr_diff(va, vb, out, new_ctx)
        elif isinstance(va, list) and isinstance(vb, list):
            if len(va) != len(vb):
                sa = {sig(x): x for x in va if isinstance(x, ast.AST)}
                sb = {sig(x): x for x in vb if isinstance(x, ast.AST)}
                added = [one_line(x) for k, x in sb.items() if k not in sa]
                removed = [one_line(x) for k, x in sa.items() if k not in sb]
                msg = []
                if added:
                    msg.append("added " + ", ".join(f"`{x}`" for x in added))
                if removed:
                    msg.append("removed " + ", ".join(f"`{x}`" for x in removed))
                out.append(f"{f}: " + "; ".join(msg) + f" in `{one_line(new_ctx)}`")
            else:
                for x, y in zip(va, vb):
                    if isinstance(x, ast.AST) and isinstance(y, ast.AST):
                        expr_diff(x, y, out, new_ctx)
                    elif x != y:
                        out.append(f"{f}: {x!r} → {y!r}")
        elif va != vb and not isinstance(va, ast.AST):
            out.append(f"{f}: {va!r} → {vb!r}")


def describe_edit(a, b, ctx):
    out = []
    expr_diff(a, b, out, ctx)
    if len(out) > 4:  # too scattered: report as a whole replacement
        return [f"rewritten: `{one_line(a)}` → `{one_line(b)}`"]
    return out


# --------------------------------------------------------------- block diff
class Differ:
    def __init__(self):
        self.edits = []

    def emit(self, op, kind, path, before=None, after=None, details=None, elif_=False, guards=()):
        def lines(n):
            if n is None:
                return ""
            if op == "MODIFIED" and is_compound(n):  # header line only
                return f"L{n.lineno}"
            return stmt_lines(n)
        self.edits.append(dict(
            op=op, kind=kind, path=" > ".join(path) if path else "<module>",
            before_lines=lines(before), after_lines=lines(after),
            before_node=before, after_node=after, details=details or [], elif_=elif_,
            guards=list(guards)))

    # pairing inside a replaced run --------------------------------------
    @staticmethod
    def can_pair(a, b):
        if type(a) is not type(b):
            return 0.0
        if isinstance(a, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            return 1.0 if a.name == b.name else 0.0
        if is_compound(a):
            if header_sig(a) == header_sig(b):
                return 1.0
            hs = difflib.SequenceMatcher(
                None, " ".join(one_line(x) for x in header_nodes(a)),
                " ".join(one_line(x) for x in header_nodes(b)), autojunk=False).ratio()
            return hs if hs >= 0.5 else 0.0
        r = similarity(a, b)
        return r if r >= 0.4 else 0.0

    def diff_block(self, A, B, path, elif_parent=False, guards=()):
        A, B = list(A), list(B)
        sm = difflib.SequenceMatcher(None, [sig(x) for x in A], [sig(x) for x in B], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            self.diff_run(A[i1:i2], B[j1:j2], path, elif_parent, guards)

    def diff_run(self, A, B, path, elif_parent, guards=()):
        pairs, used, last_j = [], set(), -1
        for i, a in enumerate(A):
            best, best_j = 0.0, None
            for j in range(last_j + 1, len(B)):
                if j in used:
                    continue
                s = self.can_pair(a, B[j])
                if s > best:
                    best, best_j = s, j
            if best_j is not None:
                pairs.append((i, best_j))
                used.add(best_j)
                last_j = best_j
        paired_a = {i for i, _ in pairs}
        deleted = [A[i] for i in range(len(A)) if i not in paired_a]
        inserted = [B[j] for j in range(len(B)) if j not in used]

        # wrap / unwrap detection
        absorbed_del, absorbed_ins = set(), set()
        for ins in inserted:
            if is_compound(ins):
                inner = {sig(n) for n in ast.walk(ins) if isinstance(n, ast.stmt) and n is not ins}
                wrapped = [d for d in deleted if sig(d) in inner]
                if wrapped:
                    absorbed_del |= {id(d) for d in wrapped}
                    ins._wraps = [one_line(d) for d in wrapped]
        for dele in deleted:
            if is_compound(dele) and id(dele) not in absorbed_del:
                inner = {sig(n) for n in ast.walk(dele) if isinstance(n, ast.stmt) and n is not dele}
                kept = [x for x in inserted if sig(x) in inner]
                if kept:
                    absorbed_ins |= {id(x) for x in kept}
                    dele._unwraps = [one_line(x) for x in kept]

        elif_ctx = elif_parent and len(B) == 1
        for d in deleted:
            if id(d) in absorbed_del:
                continue
            det = [f"unwrapped (kept, now unconditional): `{x}`" for x in getattr(d, "_unwraps", [])]
            self.emit("DELETED", kind_name(d, elif_parent and len(A) == 1), path, before=d,
                      details=det, guards=guards)
        for i, j in pairs:
            self.diff_node(A[i], B[j], path, elif_parent and len(A) == 1 and len(B) == 1, guards)
        for n in inserted:
            if id(n) in absorbed_ins:
                continue
            det = [f"wraps unchanged statement(s): `{x}`" for x in getattr(n, "_wraps", [])]
            self.emit("INSERTED", kind_name(n, elif_ctx and isinstance(n, ast.If)), path,
                      after=n, details=det, elif_=elif_ctx and isinstance(n, ast.If), guards=guards)

    def diff_node(self, a, b, path, is_elif=False, guards=()):
        if sig(a) == sig(b):
            return
        if not is_compound(a):
            self.emit("MODIFIED", kind_name(a), path, a, b, describe_edit(a, b, b), guards=guards)
            return
        if header_sig(a) != header_sig(b):
            det = []
            for x, y in zip(header_nodes(a), header_nodes(b)):
                det += describe_edit(x, y, y)
            if len(header_nodes(a)) != len(header_nodes(b)):
                det.append(f"`{header_text(a)}` → `{header_text(b)}`")
            kind = "Elif-Condition" if (is_elif and isinstance(a, ast.If)) else header_kind(a)
            self.emit("MODIFIED", kind, path, a, b, det, elif_=is_elif, guards=guards)
        here = path + [header_text(b, is_elif)]
        g = list(guards)
        if isinstance(b, (ast.If, ast.While)):
            g.append(b.test)
        elif isinstance(b, (ast.For, ast.AsyncFor)):
            g += [b.target, b.iter]
        for f in BLOCK_FIELDS:
            la, lb = getattr(a, f, None), getattr(b, f, None)
            if la is None and lb is None:
                continue
            la, lb = la or [], lb or []
            if [sig(x) for x in la] == [sig(x) for x in lb]:
                continue
            if f == "orelse" and isinstance(b, (ast.If,)):
                sub = here[:-1] + [f"else of `{header_text(b, is_elif)}`"]
                self.diff_block(la, lb, sub, elif_parent=True, guards=g)
            elif f == "handlers":
                for x, y in zip(la, lb):
                    self.diff_node(x, y, here, guards=g)
                if len(la) != len(lb):
                    self.diff_block(la[len(lb):], lb[len(la):], here, guards=g)
            else:
                self.diff_block(la, lb, here, guards=g)


# --------------------------------------------------------------- slicing info
def function_index(tree):
    return {n.name: n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}


def enclosing_function(tree, node):
    best = None
    for f in function_index(tree).values():
        if f.lineno <= node.lineno <= f.end_lineno:
            if best is None or f.lineno >= best.lineno:
                best = f
    return best


def input_slice(func, used_names):
    """Resolve names to parameters through local assignments (transitive)."""
    params = [a.arg for a in func.args.posonlyargs + func.args.args + func.args.kwonlyargs]
    if func.args.vararg:
        params.append(func.args.vararg.arg)
    if func.args.kwarg:
        params.append(func.args.kwarg.arg)
    deps = {}
    for n in ast.walk(func):
        if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            rhs = names_in(n.value) if n.value is not None else set()
            for t in targets:
                for name in names_in(t):
                    deps.setdefault(name, set()).update(rhs)
        if isinstance(n, (ast.For, ast.AsyncFor)):
            for name in names_in(n.target):
                deps.setdefault(name, set()).update(names_in(n.iter))
    reached, via, stack = set(), set(), list(used_names)
    seen = set()
    while stack:
        x = stack.pop()
        if x in seen:
            continue
        seen.add(x)
        if x in params:
            reached.add(x)
        elif x in deps:
            via.add(x)
            stack.extend(deps[x])
    return [p for p in params if p in reached], sorted(via)


def callers_of(tree, fname):
    out = []
    for f in function_index(tree).values():
        if f.name == fname:
            continue
        for n in ast.walk(f):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == fname:
                out.append(f.name)
                break
    return out


# --------------------------------------------------------------- main API
def extract(before_src, after_src):
    tb = strip_docstrings(ast.parse(before_src))
    ta = strip_docstrings(ast.parse(after_src))
    d = Differ()
    d.diff_block(tb.body, ta.body, [])
    edits = d.edits

    changed_funcs, slices = [], {}
    module_globals_changed = []
    for e in edits:
        node = e["after_node"] or e["before_node"]
        tree = ta if e["after_node"] is not None else tb
        f = enclosing_function(tree, node)
        if f is None:
            for n in ast.walk(node):
                if isinstance(n, (ast.Assign, ast.AnnAssign)):
                    tgts = n.targets if isinstance(n, ast.Assign) else [n.target]
                    module_globals_changed += [x for t in tgts for x in names_in(t)]
            e["function"] = None
            continue
        e["function"] = f.name
        if f.name not in changed_funcs:
            changed_funcs.append(f.name)
        used = set()
        for nd in (e["before_node"], e["after_node"]):
            if nd is None:
                continue
            for part in (header_nodes(nd) if is_compound(nd) and e["op"] == "MODIFIED" else [nd]):
                used |= names_in(part)
        for gnode in e["guards"]:  # control dependence
            used |= names_in(gnode)
        slices.setdefault(f.name, [{}, set()])
        p, v = input_slice(function_index(ta).get(f.name, f), used)
        slices[f.name][0].update(dict.fromkeys(p))
        slices[f.name][1].update(v)

    # functions that read a changed module-level global are affected too
    for g in dict.fromkeys(module_globals_changed):
        for f in function_index(ta).values():
            if g in names_in(f) and f.name not in changed_funcs:
                changed_funcs.append(f.name)
                slices.setdefault(f.name, [{}, set()])
                p, _ = input_slice(f, names_in(f))
                slices[f.name][0].update(dict.fromkeys(p))
                slices[f.name][1].add(f"global {g}")

    callers = {fn: callers_of(ta, fn) for fn in changed_funcs}
    return dict(edits=edits, changed_functions=changed_funcs, slices=slices,
                callers=callers, n_funcs_after=len(function_index(ta)),
                changed_globals=list(dict.fromkeys(module_globals_changed)))


def render(result, name="", after_src=""):
    L = []
    nf = result["n_funcs_after"]
    L.append(f"### ΔAST {name}".rstrip())
    L.append(f"# scope: {len(result['changed_functions'])}/{nf} function(s) affected, "
             f"{len(result['edits'])} edit(s)")
    for e in result["edits"]:
        loc = e["after_lines"] or e["before_lines"]
        side = "after" if e["after_lines"] else "before"
        where = e["path"]
        L.append(f"[{e['op']} {e['kind']}] {side}:{loc} | in {where}")
        b, a = e["before_node"], e["after_node"]
        if e["op"] == "MODIFIED":
            if is_compound(a):
                L.append(f"    - {header_text(b, e['elif_'])}")
                L.append(f"    + {header_text(a, e['elif_'])}")
            else:
                L.append(f"    - {one_line(b, 110)}")
                L.append(f"    + {one_line(a, 110)}")
        else:
            node, mark = (a, "+") if e["op"] == "INSERTED" else (b, "-")
            text = src(node)
            if e.get("elif_") and isinstance(node, ast.If):
                text = "el" + text
            lines = text.splitlines()
            for ln in lines[:MAX_SHOWN_LINES]:
                L.append(f"    {mark} {ln}")
            if len(lines) > MAX_SHOWN_LINES:
                L.append(f"    {mark} ... ({len(lines) - MAX_SHOWN_LINES} more lines)")
        for det in e["details"]:
            L.append(f"    • {det}")
    if result["changed_globals"]:
        L.append(f"[CHANGED GLOBALS] {', '.join(result['changed_globals'])}")
    for fn, (params, via) in result["slices"].items():
        if params or via:
            v = f" (via {', '.join(sorted(via))})" if via else ""
            L.append(f"[INPUT SLICE] {fn}: {', '.join(params) or '-'}{v}")
    for fn, cs in result["callers"].items():
        if cs:
            L.append(f"[CALLERS] {fn} ← {', '.join(cs)}")
    return "\n".join(L)


def to_json(result):
    edits = []
    for e in result["edits"]:
        edits.append({k: v for k, v in e.items() if not k.endswith("_node") and k != "guards"} | {
            "before_src": src(e["before_node"]) if e["before_node"] is not None else None,
            "after_src": src(e["after_node"]) if e["after_node"] is not None else None})
    return dict(changed_functions=result["changed_functions"],
                changed_globals=result["changed_globals"],
                input_slice={k: dict(params=list(v[0]), via=sorted(v[1]))
                             for k, v in result["slices"].items()},
                callers=result["callers"], edits=edits)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--json")
    ap.add_argument("--name", default="")
    args = ap.parse_args()
    bs = open(args.before, encoding="utf-8").read()
    as_ = open(args.after, encoding="utf-8").read()
    res = extract(bs, as_)
    print(render(res, args.name, as_))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(to_json(res), f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    sys.exit(main())
