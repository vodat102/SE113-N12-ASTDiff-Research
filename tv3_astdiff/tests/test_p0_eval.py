"""Rules of the P0 evaluator (docs/p0/handshake.md, 'Kiem thu toi thieu')."""
import csv
import json
import os
import subprocess
import sys

import pytest

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
sys.path.insert(0, SRC)
from p0_eval import classify_suite, evaluate_slot  # noqa: E402

BEFORE = '''
def f(x):
    if x == 99:
        raise ValueError("not supported before")
    return 1 if x < 10 else 0
'''
AFTER = '''
def f(x):
    if x == 99:
        return 99
    return 1 if x <= 10 else 0
'''
HIT = "def test_hit():\n    assert f(10) == 1, 'boundary'\n"
STABLE = "def test_stable():\n    assert f(3) == 1, 'stable'\n"
WRONG_ON_AFTER = "def test_wrong():\n    assert f(3) == 0, 'wrong oracle'\n"
OLD_EXPECTATION = "def test_old():\n    assert f(10) == 0, 'old rule'\n"
ERROR_BEFORE = "def test_err():\n    assert f(99) == 99, 'new branch'\n"
HEADER = "from target import f\n\n"


@pytest.fixture
def world(tmp_path):
    pairs = tmp_path / "pairs" / "PX_demo"
    pairs.mkdir(parents=True)
    (pairs / "before.py").write_text(BEFORE)
    (pairs / "after.py").write_text(AFTER)
    tests = tmp_path / "gen"

    def suite(arm, body, run=1):
        d = tests / f"run{run}" / arm / "PX_demo"
        d.mkdir(parents=True)
        (d / "test_generated.py").write_text(HEADER + body)
        return dict(slot_id=f"r{run}-PX-{arm}", run=run, pair="PX_demo", arm=arm, requested_cases=3)

    return tmp_path, suite


def run(world_tuple, slot, failed=frozenset()):
    tmp, _ = world_tuple
    return evaluate_slot(slot, str(tmp / "gen"), str(tmp / "pairs"), set(failed))


def test_assertion_hit_and_all_pass_is_detect(world):
    row, tests = run(world, world[1]("A", HIT + STABLE))
    assert (row["outcome"], row["any_hit"], row["n_strict_hits"]) == ("DETECT", 1, 1)
    assert {t["reason"] for t in tests} == {"hit", "pass->pass"}


def test_hit_plus_failure_on_after_is_broken_with_hit(world):
    row, _ = run(world, world[1]("B", HIT + WRONG_ON_AFTER))
    assert (row["outcome"], row["any_hit"]) == ("BROKEN", 1)


def test_pass_on_both_is_neutral(world):
    row, _ = run(world, world[1]("C", STABLE))
    assert (row["outcome"], row["any_hit"]) == ("NEUTRAL", 0)


def test_runtime_error_on_before_only_is_other_and_not_a_hit(world):
    row, tests = run(world, world[1]("D", ERROR_BEFORE + STABLE))
    assert (row["outcome"], row["any_hit"], row["reason"]) == ("OTHER", 0, "before_runtime_error_only")
    assert [t["reason"] for t in tests if t["strict_hit"] == 0 and t["before"] == "error"] == ["error->pass"]


def test_pass_before_fail_after_is_broken_and_marked(world):
    row, tests = run(world, world[1]("E", OLD_EXPECTATION + STABLE))
    assert (row["outcome"], row["reason"], row["any_hit"]) == ("BROKEN", "pass->fail_on_after", 0)
    assert "pass->fail" in {t["reason"] for t in tests}


def test_syntax_error_is_other_with_unobserved_hit(world):
    row, _ = run(world, world[1]("F", "def test_x(:\n    pass\n"))
    assert (row["outcome"], row["any_hit"], row["parse_ok"]) == ("OTHER", "NA", 0)
    assert row["smell_count"] == "NA"


def test_timeout_and_nodeid_mismatch_are_other():
    assert classify_suite({"t::a": "pass"}, {"<timeout>": "error"})[:3] == ("OTHER", "timeout", "NA")
    assert classify_suite({"t::a": "fail"}, {"t::b": "pass"})[:3] == ("OTHER", "nodeid_mismatch", "NA")


def test_wrong_size_is_kept_and_flagged(world):
    two, _ = run(world, world[1]("G", HIT + STABLE))
    four, _ = run(world, world[1]("G", HIT + STABLE + STABLE.replace("stable", "s2")
                                    + STABLE.replace("stable", "s3"), run=2))
    assert (two["n_cases_after"], two["size_ok"]) == (2, 0)
    assert (four["n_cases_after"], four["size_ok"], four["outcome"]) == (4, 0, "DETECT")


def test_parametrize_with_three_values_gives_three_nodeids(world):
    body = ("import pytest\n\n@pytest.mark.parametrize('x, y', [(10, 1), (3, 1), (11, 0)])\n"
            "def test_p(x, y):\n    assert f(x) == y, 'table'\n")
    row, tests = run(world, world[1]("A", body, run=3))
    assert (row["n_functions"], row["n_cases_after"], row["size_ok"]) == (1, 3, 1)
    assert len({t["nodeid"] for t in tests}) == 3 and row["outcome"] == "DETECT"


def test_missing_suite_is_generation_error_or_missing(world):
    slot = dict(slot_id="r1-PX-Z", run=1, pair="PX_demo", arm="Z", requested_cases=3)
    assert run(world, slot, {"r1-PX-Z"})[0]["reason"] == "generation_error"
    assert run(world, slot)[0]["reason"] == "missing"


def test_end_to_end_cli_writes_one_row_per_slot(world, tmp_path):
    slots = [world[1](arm, body) for arm, body in (("A", HIT), ("B", STABLE))]
    slots.append(dict(slot_id="r1-PX-C", run=1, pair="PX_demo", arm="C", requested_cases=3))
    plan = tmp_path / "plan.jsonl"
    plan.write_text("".join(json.dumps(s) + "\n" for s in slots))
    out = tmp_path / "eval"
    subprocess.run([sys.executable, os.path.join(SRC, "p0_eval.py"), "--plan", str(plan),
                    "--tests", str(tmp_path / "gen"), "--pairs", str(tmp_path / "pairs"),
                    "--out", str(out)], check=True, capture_output=True)
    rows = list(csv.DictReader(open(out / "per_suite.csv", encoding="utf-8")))
    assert [r["outcome"] for r in rows] == ["DETECT", "NEUTRAL", "OTHER"]
    assert rows[2]["generation_status"] == "missing"


def test_p0_inputs_do_not_reveal_the_pair_id(tmp_path):
    root = os.path.join(SRC, "..", "dataset", "pairs")
    subprocess.run([sys.executable, os.path.join(SRC, "run_extraction.py"), root, str(tmp_path), "--p0"],
                   check=True, capture_output=True, env={**os.environ, "PYTHONUTF8": "1"})
    with open(tmp_path / "llm_inputs.jsonl", encoding="utf-8") as f:
        rows = [json.loads(line) for line in f]
    assert len(rows) == 15
    for r in rows:
        assert r["delta_ast"].startswith("# scope:")
        assert not any(r["id"] in v for k, v in r.items() if k != "id")


RAISES = "import pytest\n\ndef test_raises():\n    with pytest.raises({exc}):\n        f({x})\n"
G_BEFORE = "def f(x):\n    return x\n"
G_AFTER = "def f(x):\n    if x < 0:\n        raise ValueError('negative')\n    return x\n"


def test_unmet_pytest_raises_is_a_failed_check_in_p0_only(tmp_path):
    from drift_eval import run_version
    (tmp_path / "before.py").write_text(G_BEFORE)
    (tmp_path / "after.py").write_text(G_AFTER)
    test = tmp_path / "test_generated.py"
    test.write_text("from target import f\n" + RAISES.format(exc="ValueError", x="-1"))

    def outcomes(**kw):
        return [list(run_version(str(tmp_path / v), [str(test)], **kw).values()) for v in ("before.py", "after.py")]

    assert outcomes(missing_raise_is_fail=True) == [["fail"], ["pass"]]
    assert outcomes() == [["error"], ["pass"]]  # pilot labels unchanged


def test_wrong_exception_type_is_still_a_runtime_error(world):
    # Before raises ValueError where the test expects KeyError; After raises nothing
    row, _ = run(world, world[1]("A", RAISES.format(exc="KeyError", x="99")))
    assert (row["outcome"], row["any_hit"]) == ("BROKEN", 0)
