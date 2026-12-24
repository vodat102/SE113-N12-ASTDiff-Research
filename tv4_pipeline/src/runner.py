"""Runner: differential pytest execution on Before and After versions in temp directories.
Classifies tests into:
  - valid_regression: pass all on After, >=1 fail (assertion) on Before
  - semantic_drift: pass all on After, pass all on Before
  - invalid_on_after: fail on After
  - syntax_error: ast.parse failed
  - collect_error: pytest collection failed
"""
import argparse
import ast
import json
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, Any, List, Optional

CURRENT_DIR = Path(__file__).resolve().parent
TV4_ROOT = CURRENT_DIR.parent


def _resolve_tv3_root() -> Path:
    candidates = [
        TV4_ROOT.parent / "tv3_astdiff",  # repo layout: SE113-N12-ASTDiff-Research/
        TV4_ROOT / "tv3_readonly" / "tv3_astdiff",
        TV4_ROOT.parent / "TV3" / "TV3_ASTDiff_Dataset" / "tv3_astdiff",
        TV4_ROOT.parent / "Nội dung hoàn thành của TV3" / "TV3_ASTDiff_Dataset" / "tv3_astdiff",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


PAIRS_DIR = _resolve_tv3_root() / "dataset" / "pairs"
ALIASES = ("target", "after", "before", "solution")


def check_syntax(file_path: Path) -> bool:
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            ast.parse(f.read())
        return True
    except Exception:
        return False


def run_single_version(target_file: Path, test_file: Path, timeout: int = 30) -> Dict[str, Any]:
    """Execute pytest on target_file within a temporary isolated directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        # Setup aliases for target
        for alias in ALIASES:
            shutil.copy(target_file, tmp / f"{alias}.py")
        
        # Copy test file
        test_dest = tmp / "test_suite.py"
        shutil.copy(test_file, test_dest)

        xml_path = tmp / "report.xml"
        env = dict(os.environ, PYTHONPATH=str(tmp), PYTHONDONTWRITEBYTECODE="1")

        cmd = [
            sys.executable, "-m", "pytest", "-q",
            "-p", "no:cacheprovider",
            "-o", "addopts=",
            f"--junitxml={xml_path}",
            "--rootdir", str(tmp),
            str(test_dest)
        ]

        try:
            proc = subprocess.run(cmd, cwd=tmp, env=env, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"status": "timeout", "tests": {}, "exit_code": -1}

        if not xml_path.exists():
            return {
                "status": "collect_error",
                "tests": {},
                "exit_code": proc.returncode,
                "stderr": proc.stderr
            }

        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()
        except Exception as e:
            return {"status": "xml_parse_error", "tests": {}, "exit_code": proc.returncode, "error": str(e)}

        tests = {}
        for tc in root.iter("testcase"):
            tid = f"{tc.get('classname', '')}::{tc.get('name', '')}"
            fail = tc.find("failure")
            err = tc.find("error")
            skipped = tc.find("skipped")

            if fail is not None:
                fail_type = fail.get("type", "")
                fail_msg = fail.get("message", "")
                tests[tid] = {"outcome": "failure", "type": fail_type, "msg": fail_msg}
            elif err is not None:
                tests[tid] = {"outcome": "error", "type": err.get("type", ""), "msg": err.get("message", "")}
            elif skipped is not None:
                tests[tid] = {"outcome": "skipped"}
            else:
                tests[tid] = {"outcome": "passed"}

        return {
            "status": "ok",
            "tests": tests,
            "exit_code": proc.returncode,
            "stdout": proc.stdout,
            "stderr": proc.stderr
        }


def evaluate_test_suite(pair_id: str, test_file: Path, method: str) -> Dict[str, Any]:
    """Evaluate a generated test file against both Before and After implementations."""
    pair_dir = PAIRS_DIR / pair_id
    before_file = pair_dir / "before.py"
    after_file = pair_dir / "after.py"

    if not before_file.exists() or not after_file.exists():
        raise FileNotFoundError(f"Missing before.py or after.py in {pair_dir}")

    # Step 1: Syntax check
    if not check_syntax(test_file):
        return {
            "pair_id": pair_id,
            "method": method,
            "syntax_ok": False,
            "collect_ok": False,
            "n_tests": 0,
            "n_pass_after": 0,
            "n_fail_before": 0,
            "pass_after_all": False,
            "fail_before_any": False,
            "discriminating_tests": 0,
            "label": "syntax_error"
        }

    # Step 2: Run on After version
    res_after = run_single_version(after_file, test_file)
    tests_after = res_after.get("tests", {})
    if not tests_after or res_after.get("status") != "ok":
        return {
            "pair_id": pair_id,
            "method": method,
            "syntax_ok": True,
            "collect_ok": False,
            "n_tests": 0,
            "n_pass_after": 0,
            "n_fail_before": 0,
            "pass_after_all": False,
            "fail_before_any": False,
            "discriminating_tests": 0,
            "label": "collect_error"
        }

    n_tests = len(tests_after)
    pass_after_ids = {tid for tid, info in tests_after.items() if info["outcome"] == "passed"}
    n_pass_after = len(pass_after_ids)
    pass_after_all = (n_pass_after == n_tests)

    # If any test fails on the newly updated code, it's invalid
    if not pass_after_all:
        return {
            "pair_id": pair_id,
            "method": method,
            "syntax_ok": True,
            "collect_ok": True,
            "n_tests": n_tests,
            "n_pass_after": n_pass_after,
            "n_fail_before": 0,
            "pass_after_all": False,
            "fail_before_any": False,
            "discriminating_tests": 0,
            "label": "invalid_on_after"
        }

    # Step 3: Run on Before version
    res_before = run_single_version(before_file, test_file)
    tests_before = res_before.get("tests", {})

    # Tests that failed on Before due to Assertion (behavioral divergence)
    fail_before_assertion_ids = set()
    for tid, info in tests_before.items():
        if info["outcome"] in ("failure", "error"):
            fail_before_assertion_ids.add(tid)

    # Discriminating tests: must pass on After AND fail on Before
    discriminating_tests = len(pass_after_ids & fail_before_assertion_ids)
    fail_before_any = len(fail_before_assertion_ids) > 0

    if fail_before_any:
        label = "valid_regression"
    else:
        label = "semantic_drift"

    return {
        "pair_id": pair_id,
        "method": method,
        "syntax_ok": True,
        "collect_ok": True,
        "n_tests": n_tests,
        "n_pass_after": n_pass_after,
        "n_fail_before": len(fail_before_assertion_ids),
        "pass_after_all": pass_after_all,
        "fail_before_any": fail_before_any,
        "discriminating_tests": discriminating_tests,
        "label": label
    }


def main():
    parser = argparse.ArgumentParser(description="Differential Test Runner (TV4)")
    parser.add_argument("--pair", type=str, help="Specific pair ID")
    parser.add_argument("--method", type=str, choices=["baseline", "astdiff", "astdiff_v2", "all"], default="all")
    args = parser.parse_args()

    pairs = [args.pair] if args.pair else sorted([p.name for p in PAIRS_DIR.glob("P*")])
    methods = ["baseline", "astdiff", "astdiff_v2"] if args.method == "all" else [args.method]

    print(f"[Runner] Evaluating methods: {methods} on pairs: {pairs[:3]}...")
    for pair_id in pairs:
        for m in methods:
            test_path = TV4_ROOT / "outputs" / m / pair_id / "test_generated.py"
            if not test_path.exists():
                continue
            eval_res = evaluate_test_suite(pair_id, test_path, m)
            print(f" -> {pair_id} [{m}]: label={eval_res['label']} (After: {eval_res['n_pass_after']}/{eval_res['n_tests']}, Before Fail: {eval_res['n_fail_before']}, Discriminating: {eval_res['discriminating_tests']})")


if __name__ == "__main__":
    main()
