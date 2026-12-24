"""Self-tests for the ΔAST extractor (run: python3 -m pytest -q tests)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from delta_ast import extract, render  # noqa: E402

BASE = '''
def f(x, y):
    t = x * 2
    if t > y:
        return 1
    return 0
'''


def edits(before, after):
    return extract(before, after)["edits"]


def test_identical_code_has_no_edits():
    assert edits(BASE, BASE) == []


def test_comment_docstring_and_formatting_are_ignored():
    noisy = '''
def f(x,   y):
    """Docstring added."""
    t = x*2   # comment
    if (t > y):
        return 1

    return 0
'''
    assert edits(BASE, noisy) == []


def test_relational_operator_change():
    e = edits(BASE, BASE.replace("t > y", "t >= y"))
    assert len(e) == 1
    assert e[0]["op"] == "MODIFIED" and e[0]["kind"] == "If-Condition"
    assert any("`>` → `>=`" in d for d in e[0]["details"])


def test_inserted_guard_and_input_slice():
    after = BASE.replace("    return 0", "    if x < 0:\n        return -1\n    return 0")
    r = extract(BASE, after)
    assert [x["op"] for x in r["edits"]] == ["INSERTED"]
    assert list(r["slices"]["f"][0]) == ["x"]


def test_slice_follows_local_definitions_and_guards():
    after = BASE.replace("return 1", "return 2")
    r = extract(BASE, after)
    params, via = r["slices"]["f"]
    assert set(params) == {"x", "y"} and "t" in via  # guard `t > y`, t = x * 2


def test_new_elif_wrapping_existing_statement():
    b = "def g(a):\n    if a > 1:\n        return 1\n    else:\n        return 2\n"
    a = "def g(a):\n    if a > 1:\n        return 1\n    elif a > 0:\n        return 2\n    else:\n        return 3\n"
    e = edits(b, a)
    assert len(e) == 1 and e[0]["kind"] == "Elif-Branch"
    assert any("wraps unchanged" in d for d in e[0]["details"])


def test_unchanged_functions_are_not_reported():
    b = BASE + "\n\ndef h():\n    return 5\n"
    a = BASE.replace("t > y", "t < y") + "\n\ndef h():\n    return 5\n"
    r = extract(b, a)
    assert r["changed_functions"] == ["f"]
    assert "def h" not in render(r)


def test_module_global_change_marks_reader_function():
    b = "LIMIT = 3\n\ndef ok(n):\n    return n <= LIMIT\n"
    a = "LIMIT = 4\n\ndef ok(n):\n    return n <= LIMIT\n"
    r = extract(b, a)
    assert r["changed_globals"] == ["LIMIT"] and "ok" in r["changed_functions"]
