"""P0 differential evaluation (configurations A-G), driven by the 315-slot plan.

Every slot of experiments/p0/plan.jsonl gets exactly one row in per_suite.csv,
including slots whose generation failed. Each generated suite is executed on the
Before and the After version of its pair (same harness as drift_eval.py) and the
two runs are matched by pytest nodeid (parametrized cases are separate nodeids).

Test level (per_test.csv)
  strict_hit = 1  iff the same nodeid FAILS A CHECK on Before and PASSES on After.
                  A failed check is an AssertionError or an unmet pytest.raises
                  expectation (the code ran but "DID NOT RAISE"). A runtime error on Before followed by a pass on After
                  is recorded as reason "error->pass", not as a hit.

Suite level (per_suite.csv), first matching rule wins
  1 OTHER    no test file / no generation (generation_error) / syntax or
             collection error / timeout / no tests / nodeids differ between versions
  2 BROKEN   any test fails or errors on After (any_hit is still computed)
  3 DETECT   all tests pass on After and >= 1 strict hit
  4 NEUTRAL  all tests pass on both versions
  5 OTHER    anything else (e.g. only runtime errors on Before, skip / xfail)
  any_hit = 1 if >= 1 strict hit, 0 if none, NA when the two runs cannot be matched (rule 1).

Size: n_functions (test functions in the file), n_cases_after (collected nodeids on
After), size_ok = (n_cases_after == requested_cases). Smells: smell_detector.py,
counted once per (test function, smell type); NA when the file does not parse.

Usage (from tv3_astdiff/):
  python3 src/p0_eval.py --plan ../experiments/p0/plan.jsonl \
      --tests ../experiments/p0/generated_tests --pairs dataset/pairs \
      --out ../experiments/p0/evaluation [--requests ../experiments/p0/requests.jsonl] [--jobs 2]
"""
import argparse
import ast
import csv
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drift_eval import run_version  # noqa: E402
from smell_detector import analyse_file, production_functions, test_functions  # noqa: E402

SUITE_COLS = ["slot_id", "run", "pair", "arm", "generation_status", "outcome", "reason", "any_hit",
              "n_strict_hits", "n_functions", "n_cases_after", "requested_cases", "size_ok",
              "smell_count", "smelly_functions", "parse_ok", "test_path"]
TEST_COLS = ["slot_id", "run", "pair", "arm", "nodeid", "before", "after", "strict_hit", "reason", "log_path"]
SPECIAL = ("<timeout>", "<no-report>", "<no-tests-collected>")


def test_reason(b, a):
    if b == "fail" and a == "pass":
        return "hit"
    if a == "pass":
        return {"pass": "pass->pass", "error": "error->pass"}.get(b, f"{b}->pass")
    if b == "pass":
        return f"pass->{a}"  # passes on Before, not on After: expectation of the old version
    return f"{b}->{a}"


def classify_suite(rb, ra):
    """Return (outcome, reason, any_hit, n_hits, per_test) for the two {nodeid: status} maps."""
    def broken_run(r):
        return (not r or any(k in SPECIAL for k in r) or any(v == "collect_error" for v in r.values()))
    if broken_run(ra):
        why = next((k.strip("<>") for k in ra if k in SPECIAL), "collection_error_after")
        return "OTHER", why, "NA", 0, []
    if broken_run(rb):
        return "OTHER", "collection_error_before", "NA", 0, []
    if set(rb) != set(ra):
        return "OTHER", "nodeid_mismatch", "NA", 0, []
    per_test = []
    for tid in sorted(ra):
        b, a = rb[tid], ra[tid]
        per_test.append(dict(nodeid=tid, before=b, after=a, strict_hit=int(b == "fail" and a == "pass"),
                             reason=test_reason(b, a)))
    hits = sum(t["strict_hit"] for t in per_test)
    any_hit = int(hits > 0)
    after = [t["after"] for t in per_test]
    if any(v in ("fail", "error") for v in after):
        wrong_way = any(t["before"] == "pass" and t["after"] == "fail" for t in per_test)
        return "BROKEN", "pass->fail_on_after" if wrong_way else "fails_on_after", any_hit, hits, per_test
    if all(v == "pass" for v in after):
        if hits:
            return "DETECT", "", any_hit, hits, per_test
        if all(t["before"] == "pass" for t in per_test):
            return "NEUTRAL", "", any_hit, hits, per_test
        return "OTHER", "before_runtime_error_only", any_hit, hits, per_test
    return "OTHER", "skipped_or_xfail_on_after", any_hit, hits, per_test


def count_functions_and_smells(path, after_py):
    try:
        tree = ast.parse(open(path, encoding="utf-8").read())
    except (SyntaxError, ValueError):
        return "NA", "NA", "NA", False
    n_fun = sum(1 for _ in test_functions(tree))
    smells = analyse_file(path, production_functions(after_py))
    return n_fun, sum(len(v) for v in smells.values()), sum(1 for v in smells.values() if v), True


def load_failed_generations(requests_path):
    """slot_ids whose generation ended without a successful response (from TV4's requests.jsonl)."""
    if not requests_path or not os.path.exists(requests_path):
        return set()
    ok, err = set(), set()
    with open(requests_path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            sid = r.get("slot_id")
            if sid:
                (err if r.get("error") else ok).add(sid)
    return err - ok


def evaluate_slot(slot, tests_root, pairs_root, failed):
    r, pair, arm = slot["run"], slot["pair"], slot["arm"]
    rel = os.path.join(f"run{r}", arm, pair, "test_generated.py")
    path = os.path.join(tests_root, rel)
    base = dict(slot_id=slot["slot_id"], run=r, pair=pair, arm=arm,
                requested_cases=slot.get("requested_cases", 3), test_path=rel.replace(os.sep, "/"))
    if not os.path.isfile(path):
        status = "generation_error" if slot["slot_id"] in failed else "missing"
        return base | dict(generation_status=status, outcome="OTHER", reason=status, any_hit="NA",
                           n_strict_hits=0, n_functions="NA", n_cases_after="NA", size_ok="NA",
                           smell_count="NA", smelly_functions="NA", parse_ok="NA"), []
    pdir = os.path.join(pairs_root, pair)
    rb = run_version(os.path.join(pdir, "before.py"), [path], pair, missing_raise_is_fail=True)
    ra = run_version(os.path.join(pdir, "after.py"), [path], pair, missing_raise_is_fail=True)
    outcome, reason, any_hit, hits, per_test = classify_suite(rb, ra)
    n_cases = len(ra) if not any(k in SPECIAL for k in ra) and \
        not any(v == "collect_error" for v in ra.values()) else "NA"
    n_fun, smell_count, smelly, parse_ok = count_functions_and_smells(path, os.path.join(pdir, "after.py"))
    size_ok = "NA" if n_cases == "NA" else int(n_cases == base["requested_cases"])
    row = base | dict(generation_status="ok", outcome=outcome, reason=reason, any_hit=any_hit,
                      n_strict_hits=hits, n_functions=n_fun, n_cases_after=n_cases, size_ok=size_ok,
                      smell_count=smell_count, smelly_functions=smelly, parse_ok=int(parse_ok))
    tests = [dict(slot_id=slot["slot_id"], run=r, pair=pair, arm=arm, log_path=base["test_path"]) | t
             for t in per_test]
    return row, tests


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--tests", required=True)
    ap.add_argument("--pairs", default="dataset/pairs")
    ap.add_argument("--out", required=True)
    ap.add_argument("--requests", default=None)
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    plan = [json.loads(x) for x in open(a.plan, encoding="utf-8") if x.strip()]
    ids = [p["slot_id"] for p in plan]
    if len(ids) != len(set(ids)):
        sys.exit("plan.jsonl contains duplicate slot_id")
    failed = load_failed_generations(a.requests)
    with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
        results = list(ex.map(lambda s: evaluate_slot(s, a.tests, a.pairs, failed), plan))
    order = {s["slot_id"]: (s["run"], s["arm"], s["pair"]) for s in plan}
    results.sort(key=lambda rt: order[rt[0]["slot_id"]])
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "per_suite.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, SUITE_COLS)
        w.writeheader()
        w.writerows(r for r, _ in results)
    with open(os.path.join(a.out, "per_test.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, TEST_COLS)
        w.writeheader()
        for _, tests in results:
            w.writerows(tests)
    n = {}
    for r, _ in results:
        n[r["outcome"]] = n.get(r["outcome"], 0) + 1
    print(f"slots={len(results)} " + " ".join(f"{k}={v}" for k, v in sorted(n.items())))


if __name__ == "__main__":
    main()
