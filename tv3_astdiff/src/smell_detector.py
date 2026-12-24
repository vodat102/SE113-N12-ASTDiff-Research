"""Static test-smell detector for pytest files (AST-based, stdlib only).

Smell definitions follow tsDetect (Peruma et al., 2020) / PyNose (Wang et
al., 2021), adapted to pytest's bare `assert`:

  AssertionRoulette     >1 assert in a test and at least one has no message
  EagerTest             test calls >1 distinct production function
  MagicNumberTest       an assert contains a numeric literal not in {0, 1, -1}
  EmptyTest             body is only pass / docstring / ...
  UnknownTest           no assert and no pytest.raises / pytest.warns
  ConditionalTestLogic  if / for / while / comprehension inside the test
  ExceptionHandling     try/except in the test (instead of pytest.raises)
  RedundantAssertion    assert of a constant, or `x == x`-style comparison
  DuplicateAssert       the same assert statement appears twice
  SleepyTest            call to time.sleep / sleep
  RedundantPrint        call to print

Production functions = top-level functions of the module under test
(pass it with --prod, e.g. the pair's after.py).

Usage:
  python3 src/smell_detector.py TEST_FILE_OR_DIR [...] --prod after.py [--json out.json]
"""
import argparse
import ast
import json
import os
import sys

SMELLS = ["AssertionRoulette", "EagerTest", "MagicNumberTest", "EmptyTest",
          "UnknownTest", "ConditionalTestLogic", "ExceptionHandling",
          "RedundantAssertion", "DuplicateAssert", "SleepyTest", "RedundantPrint"]


def production_functions(path):
    if not path:
        return set()
    tree = ast.parse(open(path, encoding="utf-8").read())
    return {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))} | \
           {n.name for n in tree.body if isinstance(n, ast.ClassDef)}


def test_functions(tree):
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test"):
            yield n.name, n
        elif isinstance(n, ast.ClassDef) and n.name.startswith("Test"):
            for m in n.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and m.name.startswith("test"):
                    yield f"{n.name}.{m.name}", m


def call_name(c):
    f = c.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        base = f.value.id if isinstance(f.value, ast.Name) else ""
        return f"{base}.{f.attr}" if base else f.attr
    return ""


def is_magic(node):
    return isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) \
        and not isinstance(node.value, bool) and node.value not in (0, 1, -1)


def analyse_test(fn, prod):
    found = {}
    body = [s for s in fn.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]
    asserts = [n for n in ast.walk(fn) if isinstance(n, ast.Assert)]
    calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call)]
    names = [call_name(c) for c in calls]
    uses_raises = any(n in ("pytest.raises", "raises", "pytest.warns", "warns") for n in names)

    if len(asserts) > 1 and any(a.msg is None for a in asserts):
        found["AssertionRoulette"] = len(asserts)
    prod_called = {n.split(".")[-1] for n in names} & prod
    if len(prod_called) > 1:
        found["EagerTest"] = sorted(prod_called)
    magic = [a.lineno for a in asserts if any(is_magic(x) for x in ast.walk(a.test))]
    if magic:
        found["MagicNumberTest"] = len(magic)
    if not body or all(isinstance(s, ast.Pass) or
                       (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)) for s in body):
        found["EmptyTest"] = True
    elif not asserts and not uses_raises:
        found["UnknownTest"] = True
    cond = [n for n in ast.walk(fn) if isinstance(n, (ast.If, ast.For, ast.While, ast.ListComp,
                                                       ast.SetComp, ast.DictComp, ast.GeneratorExp))]
    if cond:
        found["ConditionalTestLogic"] = len(cond)
    if any(isinstance(n, ast.Try) for n in ast.walk(fn)):
        found["ExceptionHandling"] = True
    red = 0
    for a in asserts:
        t = a.test
        if isinstance(t, ast.Constant):
            red += 1
        elif isinstance(t, ast.Compare) and len(t.comparators) == 1 and \
                ast.dump(t.left) == ast.dump(t.comparators[0]):
            red += 1
    if red:
        found["RedundantAssertion"] = red
    dumps = [ast.dump(a) for a in asserts]
    dup = len(dumps) - len(set(dumps))
    if dup:
        found["DuplicateAssert"] = dup
    if any(n in ("time.sleep", "sleep") for n in names):
        found["SleepyTest"] = True
    if "print" in names:
        found["RedundantPrint"] = True
    return found


def analyse_file(path, prod):
    tree = ast.parse(open(path, encoding="utf-8").read())
    return {name: analyse_test(fn, prod) for name, fn in test_functions(tree)}


def collect(paths):
    for p in paths:
        if os.path.isdir(p):
            for r, _, fs in os.walk(p):
                for f in sorted(fs):
                    if f.startswith("test") and f.endswith(".py"):
                        yield os.path.join(r, f)
        else:
            yield p


def summarise(per_test):
    counts = {s: 0 for s in SMELLS}
    for smells in per_test.values():
        for s in smells:
            counts[s] += 1
    n = len(per_test)
    smelly = sum(1 for v in per_test.values() if v)
    return dict(n_tests=n, smelly_tests=smelly,
                total_smell_instances=sum(counts.values()),
                smells_per_test=round(sum(counts.values()) / n, 2) if n else 0.0,
                by_type=counts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--prod", help="module under test (after.py)")
    ap.add_argument("--json")
    a = ap.parse_args()
    prod = production_functions(a.prod)
    per_test = {}
    for f in collect(a.paths):
        try:
            for k, v in analyse_file(f, prod).items():
                per_test[f"{f}::{k}"] = v
        except SyntaxError as e:
            print(f"[skip] {f}: syntax error {e}", file=sys.stderr)
    for k, v in per_test.items():
        print(f"{k}: {', '.join(v) if v else '-'}")
    s = summarise(per_test)
    print(json.dumps(s, indent=2))
    if a.json:
        json.dump(dict(summary=s, per_test=per_test), open(a.json, "w"), indent=2, default=list)


if __name__ == "__main__":
    main()
