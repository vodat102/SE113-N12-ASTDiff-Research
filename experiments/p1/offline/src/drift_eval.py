"""Differential evaluation of generated regression tests: Before vs After.

Each generated test is executed twice: against the Before version and the
After version of its pair, and classified:

  DETECT   fails on Before, passes on After  -> captures the new behaviour
           (`verdict` keeps the original pilot label, which also counts a runtime
           error on Before; `strict_hit` = 1 only for an assertion failure on Before)
  NEUTRAL  passes on both                    -> exercises unchanged behaviour only
  STALE    passes on Before, fails on After  -> oracle encodes the OLD logic
                                               (strongest form of semantic drift)
  BROKEN   fails on After (and Before)        -> invalid test (wrong oracle / error)

Pair-level verdict (protocol of Section IV.B.3 in the paper):
  valid_regression  every test passes on After AND >= 1 test fails on Before
  semantic_drift    every test passes on After AND every test passes on Before
  invalid_on_after  >= 1 test fails (or errors) on After

Pair-level metrics (per method):
  Regression Catch Rate (RCR) = pairs with >= 1 DETECT test / evaluated pairs
  Semantic Drift Rate (SDR)   = 1 - RCR   (suite never observes the change)
  Stale-Oracle Rate           = pairs with >= 1 STALE test / evaluated pairs
Test-level: valid rate (passes on After), detect ratio, stale ratio.

Expected layout (one folder per method, one sub-folder per pair):
  generated_tests/<method>/<PAIR_ID>/test_*.py
Tests may import the code under test as `target`, `after`, `before`, or
`solution` (all four names are bound to the version being executed), e.g.
  from target import late_checkout_fee

Usage:
  python3 src/drift_eval.py [generated_tests] [dataset/pairs] [outputs/eval]
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ALIASES = ("target", "after", "before", "solution")
TIMEOUT = 60


def run_version(code_path, test_files, extra_alias=None, missing_raise_is_fail=False):
    """Run pytest on test_files with the given implementation; return {test_id: outcome}.

    missing_raise_is_fail (P0 only): an unmet pytest.raises expectation ("DID NOT RAISE") is a
    failed check ("fail"), not a runtime error. The pilot keeps the default and its labels.
    """
    with tempfile.TemporaryDirectory() as tmp:
        for alias in ALIASES + ((extra_alias,) if extra_alias else ()):
            shutil.copy(code_path, os.path.join(tmp, f"{alias}.py"))
        for t in test_files:
            shutil.copy(t, os.path.join(tmp, os.path.basename(t)))
        xml = os.path.join(tmp, "report.xml")
        # tests never see API keys or credentials of the generation environment
        env = {k: v for k, v in os.environ.items() if not any(t in k.upper() for t in ("API_KEY", "TOKEN", "SECRET"))}
        env.update(PYTHONPATH=tmp, PYTHONDONTWRITEBYTECODE="1")
        try:
            subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                            "-o", "addopts=", f"--junitxml={xml}", "--rootdir", tmp,
                            *[os.path.basename(t) for t in test_files]],
                           cwd=tmp, env=env, capture_output=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            return {"<timeout>": "error"}
        if not os.path.exists(xml):
            return {"<no-report>": "error"}
        res = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            tid = f"{tc.get('classname', '')}::{tc.get('name')}"
            if tc.find("failure") is not None:
                f = tc.find("failure")
                txt = (f.get("message") or "") + "\n" + (f.text or "")
                # assertion failure vs. any other exception raised by the test body
                is_assert = txt.lstrip().startswith(("AssertionError", "assert ")) or "\nE   assert" in txt \
                    or "\nE   AssertionError" in txt \
                    or (missing_raise_is_fail and txt.lstrip().startswith("Failed: DID NOT RAISE"))
                res[tid] = "fail" if is_assert else "error"
            elif tc.find("error") is not None:
                msg = tc.find("error").get("message") or ""
                res[tid] = "collect_error" if "collection failure" in msg else "error"
            elif tc.find("skipped") is not None:
                res[tid] = "skipped"
            else:
                res[tid] = "pass"
        return res or {"<no-tests-collected>": "error"}


def classify(b, a):
    if a == "pass":
        return "DETECT" if b in ("fail", "error") else "NEUTRAL"
    if b == "pass":
        return "STALE"
    return "BROKEN"


def evaluate(tests_root, pairs_root, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    rows, summary = [], {}
    for method in sorted(os.listdir(tests_root)):
        mdir = os.path.join(tests_root, method)
        if not os.path.isdir(mdir):
            continue
        pair_stats = []
        for pid in sorted(os.listdir(mdir)):
            tdir = os.path.join(mdir, pid)
            pdir = os.path.join(pairs_root, pid)
            if not (os.path.isdir(tdir) and os.path.isdir(pdir)):
                continue
            tests = [os.path.join(tdir, f) for f in sorted(os.listdir(tdir))
                     if f.startswith("test") and f.endswith(".py")]
            if not tests:
                continue
            rb = run_version(os.path.join(pdir, "before.py"), tests, pid)
            ra = run_version(os.path.join(pdir, "after.py"), tests, pid)
            cls = {}
            for tid in sorted(set(rb) | set(ra)):
                c = classify(rb.get(tid, "error"), ra.get(tid, "error"))
                cls[tid] = c
                bb, aa = rb.get(tid, "-"), ra.get(tid, "-")
                rows.append(dict(method=method, pair=pid, test=tid, before=bb, after=aa, verdict=c,
                                 strict_hit=int(bb == "fail" and aa == "pass")))
            collected = not any(k.startswith("<") for k in ra)
            # IV.C outcome (exactly one per pair; BROKEN checked first)
            if not collected or not ra or any(v == "collect_error" for v in ra.values()):
                outcome = "OTHER"           # syntax error / nothing collected / timeout
            elif any(v != "pass" for v in ra.values()):
                outcome = "BROKEN"          # some test fails or errors on After
            elif any(v == "fail" for v in rb.values()):
                outcome = "DETECT"          # >= 1 AssertionError on Before
            elif all(v == "pass" for v in rb.values()):
                outcome = "NEUTRAL"         # passes on both versions
            else:
                outcome = "OTHER"           # fails on Before only via a non-assertion error
            verdict = {"DETECT": "valid_regression", "NEUTRAL": "semantic_drift",
                       "BROKEN": "invalid_on_after", "OTHER": "other"}[outcome]
            pair_stats.append(dict(pair=pid, collected=collected, n=len(cls), pair_verdict=verdict, outcome=outcome,
                                   detect=sum(v == "DETECT" for v in cls.values()),
                                   neutral=sum(v == "NEUTRAL" for v in cls.values()),
                                   stale=sum(v == "STALE" for v in cls.values()),
                                   broken=sum(v == "BROKEN" for v in cls.values())))
        if not pair_stats:
            continue
        P = len(pair_stats)
        N = sum(p["n"] for p in pair_stats)
        tot = {k: sum(p[k] for p in pair_stats) for k in ("detect", "neutral", "stale", "broken")}
        rcr = sum(p["detect"] > 0 for p in pair_stats) / P
        summary[method] = dict(
            pairs_evaluated=P,
            collect_rate=round(100 * sum(p["collected"] for p in pair_stats) / P, 1),
            n_tests=N, **{f"tests_{k}": v for k, v in tot.items()},
            valid_rate=round(100 * (tot["detect"] + tot["neutral"]) / N, 1) if N else 0,
            detect_ratio=round(100 * tot["detect"] / N, 1) if N else 0,
            stale_ratio=round(100 * tot["stale"] / N, 1) if N else 0,
            regression_catch_rate=round(100 * rcr, 1),
            semantic_drift_rate=round(100 * (1 - rcr), 1),
            stale_oracle_pair_rate=round(100 * sum(p["stale"] > 0 for p in pair_stats) / P, 1),
            pairs_valid_regression=sum(p["pair_verdict"] == "valid_regression" for p in pair_stats),
            pairs_semantic_drift=sum(p["pair_verdict"] == "semantic_drift" for p in pair_stats),
            pairs_invalid_on_after=sum(p["pair_verdict"] == "invalid_on_after" for p in pair_stats),
            outcome_counts={o: sum(p["outcome"] == o for p in pair_stats)
                            for o in ("DETECT", "NEUTRAL", "BROKEN", "OTHER")},
            strict_valid_regression_rate=round(100 * sum(p["pair_verdict"] == "valid_regression"
                                                         for p in pair_stats) / P, 1),
            per_pair=pair_stats)
    with open(os.path.join(out_dir, "drift_per_test.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["method", "pair", "test", "before", "after", "verdict", "strict_hit"])
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(out_dir, "drift_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return summary


def main():
    tests_root = sys.argv[1] if len(sys.argv) > 1 else "generated_tests"
    pairs_root = sys.argv[2] if len(sys.argv) > 2 else "dataset/pairs"
    out_dir = sys.argv[3] if len(sys.argv) > 3 else "outputs/eval"
    s = evaluate(tests_root, pairs_root, out_dir)
    for m, v in s.items():
        oc = v["outcome_counts"]; N = v["pairs_evaluated"]
        print(f"{m:14s} N={N:2d} tests={v['n_tests']:3d}  DETECT={oc['DETECT']}  NEUTRAL={oc['NEUTRAL']}  "
              f"BROKEN={oc['BROKEN']}  OTHER={oc['OTHER']}")


if __name__ == "__main__":
    main()
