"""Metrics aggregation & Test Smell analysis.
Integrates TV3's static smell detector and generates:
  - results/results.csv
  - results/summary.json
"""
import argparse
import ast
import csv
import json
import os
import sys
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


_TV3_ROOT = _resolve_tv3_root()
TV3_SRC_DIR = _TV3_ROOT / "src"
PAIRS_DIR = _TV3_ROOT / "dataset" / "pairs"

# Add TV3 src to path to reuse smell detector directly (strict read-only)
if str(TV3_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(TV3_SRC_DIR))

try:
    from smell_detector import analyse_file, production_functions, summarise as summarise_smells
except ImportError:
    analyse_file = None
    production_functions = None
    summarise_smells = None

from runner import evaluate_test_suite


def compute_smells_for_test(test_file: Path, pair_id: str) -> Dict[str, Any]:
    """Compute test smells using TV3's smell detector without modifying any TV3 files."""
    if analyse_file is None or not test_file.exists():
        return {"n_smells": 0, "smells": {}}

    prod_file = PAIRS_DIR / pair_id / "after.py"
    prod = production_functions(str(prod_file)) if prod_file.exists() else set()

    try:
        smell_details = analyse_file(str(test_file), prod)
        total_smells = sum(len(v) for v in smell_details.values() if isinstance(v, dict))
        return {"n_smells": total_smells, "smells": smell_details}
    except Exception:
        return {"n_smells": 0, "smells": {}}


def aggregate_experiment_results(
    pairs: List[str],
    methods: List[str],
    outputs_dir: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    base_outputs_dir = outputs_dir if outputs_dir is not None else (TV4_ROOT / "outputs")
    rows = []
    for pair_id in pairs:
        for method in methods:
            test_file = base_outputs_dir / method / pair_id / "test_generated.py"
            if not test_file.exists():
                continue

            res = evaluate_test_suite(pair_id, test_file, method)
            smell_info = compute_smells_for_test(test_file, pair_id)

            row = {
                "pair_id": pair_id,
                "method": method,
                "syntax_ok": res["syntax_ok"],
                "collect_ok": res["collect_ok"],
                "n_tests": res["n_tests"],
                "n_pass_after": res["n_pass_after"],
                "n_fail_before": res["n_fail_before"],
                "pass_after_all": res["pass_after_all"],
                "fail_before_any": res["fail_before_any"],
                "discriminating_tests": res["discriminating_tests"],
                "label": res["label"],
                "n_smells": smell_info["n_smells"],
                "smell_breakdown": json.dumps(smell_info["smells"])
            }
            rows.append(row)
    return rows


def export_results(rows: List[Dict[str, Any]], results_dir: Path, csv_name: str = "results.csv", summary_name: str = "summary.json"):
    results_dir.mkdir(parents=True, exist_ok=True)
    csv_file = results_dir / csv_name
    summary_file = results_dir / summary_name

    if rows:
        fieldnames = list(rows[0].keys())
        with open(csv_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    # Load existing summary if present to merge
    summary = {}
    if summary_file.exists():
        try:
            with open(summary_file, "r", encoding="utf-8") as f:
                summary = json.load(f)
        except Exception:
            summary = {}

    methods = sorted({r["method"] for r in rows})
    for m in methods:
        m_rows = [r for r in rows if r["method"] == m]
        total = len(m_rows)
        if total == 0:
            continue

        n_valid_reg = sum(1 for r in m_rows if r["label"] == "valid_regression")
        n_drift = sum(1 for r in m_rows if r["label"] == "semantic_drift")
        n_invalid = sum(1 for r in m_rows if r["label"] == "invalid_on_after")
        n_syntax_err = sum(1 for r in m_rows if r["label"] == "syntax_error")
        n_collect_err = sum(1 for r in m_rows if r["label"] == "collect_error")

        tot_tests = sum(r["n_tests"] for r in m_rows)
        tot_disc_tests = sum(r["discriminating_tests"] for r in m_rows)
        tot_smells = sum(r["n_smells"] for r in m_rows)

        rcr = round(n_valid_reg / total * 100, 2)
        sdr = round(n_drift / total * 100, 2)

        summary[m] = {
            "total_pairs_evaluated": total,
            "valid_regression_count": n_valid_reg,
            "semantic_drift_count": n_drift,
            "invalid_on_after_count": n_invalid,
            "syntax_error_count": n_syntax_err,
            "collect_error_count": n_collect_err,
            "regression_catch_rate_percent": rcr,
            "semantic_drift_rate_percent": sdr,
            "total_tests_generated": tot_tests,
            "total_discriminating_tests": tot_disc_tests,
            "avg_discriminating_tests_per_pair": round(tot_disc_tests / total, 2) if total else 0.0,
            "total_test_smells": tot_smells,
            "avg_smells_per_test": round(tot_smells / tot_tests, 2) if tot_tests else 0.0
        }

    with open(summary_file, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"[Metrics] Saved: {csv_file}")
    print(f"[Metrics] Saved: {summary_file}")
    return summary


def main():
    parser = argparse.ArgumentParser(description="Metrics Generator (TV4)")
    parser.add_argument("--pair", type=str, help="Specific pair ID")
    parser.add_argument("--methods", nargs="+", default=["baseline", "astdiff"])
    parser.add_argument("--csv-name", type=str, default="results.csv")
    args = parser.parse_args()

    pairs = [args.pair] if args.pair else sorted([p.name for p in PAIRS_DIR.glob("P*")])
    rows = aggregate_experiment_results(pairs, args.methods)
    summary = export_results(rows, TV4_ROOT / "results", csv_name=args.csv_name)
    print("\nSummary Results:")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
