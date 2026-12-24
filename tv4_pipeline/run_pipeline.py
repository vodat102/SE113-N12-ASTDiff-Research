"""End-to-End Orchestrator for TV4 + TV3 Pipeline (pipeline_hoan_chinh):
TV3 llm_inputs.jsonl -> TV4 Baseline & 2-Stage ΔAST (v1 & v2)
-> generated_tests/ (baseline, delta_ast, delta_ast_v2)
-> TV4 Runner & Metrics -> TV3 drift_eval.py & run_smells.py
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

CURRENT_DIR = Path(__file__).resolve().parent
SRC_DIR = CURRENT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from baseline import load_pairs, run_baseline_for_pair, DEFAULT_INPUTS_PATH, _resolve_tv3_root
from pipeline_2stage import run_pipeline_for_pair
from metrics import aggregate_experiment_results, export_results


COMPAT_METHOD_MAP = {
    "baseline": "baseline",
    "astdiff": "delta_ast",
    "astdiff_v2": "delta_ast_v2",
}


def is_valid_generated_test(test_file: Path) -> bool:
    """Return True if test_generated.py exists, > 50 bytes, and does not contain '(mock)'."""
    if not test_file.exists() or not test_file.is_file():
        return False
    if test_file.stat().st_size <= 50:
        return False
    try:
        content = test_file.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False
    return "(mock)" not in content


def sync_run_to_canonical(
    run_outputs_dir: Path,
    work_root: Path,
    pair_ids: List[str],
    methods: List[str],
) -> None:
    """Copy final run outputs to <work_root>/outputs and <work_root>/generated_tests for TV3 compatibility."""
    canonical_outputs = work_root / "outputs"
    canonical_compat = work_root / "generated_tests"

    for method in methods:
        compat_method = COMPAT_METHOD_MAP[method]
        for pid in pair_ids:
            src_pair_dir = run_outputs_dir / method / pid
            if not src_pair_dir.exists():
                continue

            dst_pair_dir = canonical_outputs / method / pid
            dst_pair_dir.mkdir(parents=True, exist_ok=True)
            for item in src_pair_dir.iterdir():
                if item.is_file():
                    shutil.copy2(item, dst_pair_dir / item.name)

            src_test = src_pair_dir / "test_generated.py"
            if src_test.exists():
                dst_compat_dir = canonical_compat / compat_method / pid
                dst_compat_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_test, dst_compat_dir / "test_generated.py")


def run_tv3_evaluation(generated_dir: Path, eval_out_dir: Path, tv3_root: Path) -> None:
    """Run TV3's drift_eval.py and run_smells.py over generated_tests/ without modifying TV3 files."""
    drift_script = tv3_root / "src" / "drift_eval.py"
    smell_script = tv3_root / "src" / "run_smells.py"
    pairs_dir = tv3_root / "dataset" / "pairs"

    if not generated_dir.exists():
        print(f"[TV3 Eval] Skip: {generated_dir} not found.")
        return

    eval_out_dir.mkdir(parents=True, exist_ok=True)

    if drift_script.exists():
        print(f"\n--- Running TV3 drift_eval.py -> {eval_out_dir} ---")
        subprocess.run(
            [sys.executable, str(drift_script), str(generated_dir), str(pairs_dir), str(eval_out_dir)],
            check=True,
        )

    if smell_script.exists():
        print(f"\n--- Running TV3 run_smells.py -> {eval_out_dir} ---")
        subprocess.run(
            [sys.executable, str(smell_script), str(generated_dir), str(pairs_dir), str(eval_out_dir)],
            check=True,
        )


def run_experiment(
    target_pair: Optional[str] = None,
    run_all: bool = False,
    mock: bool = False,
    runs: int = 1,
    skip_existing: bool = False,
    inputs_path: Optional[Path] = None,
    output_root: Optional[Path] = None,
    run_tv3_eval: bool = False,
):
    if runs < 1:
        raise ValueError("--runs must be >= 1")

    work_root = output_root.resolve() if output_root is not None else CURRENT_DIR
    resolved_inputs = inputs_path.resolve() if inputs_path is not None else DEFAULT_INPUTS_PATH
    tv3_root = _resolve_tv3_root()

    print("=" * 70)
    print("TV4 EXPERIMENTAL PIPELINE: Baseline vs 2-Stage ΔAST (v1 & v2) Test Generation")
    print("=" * 70)
    print(f"Inputs      : {resolved_inputs}")
    print(f"TV3 root    : {tv3_root}")
    print(f"Output root : {work_root}")

    pairs = load_pairs(resolved_inputs)
    if target_pair:
        target_pairs = [p for p in pairs if p["id"] == target_pair]
        if not target_pairs:
            print(f"Error: Pair {target_pair} not found.")
            sys.exit(1)
    elif run_all:
        target_pairs = pairs
    else:
        target_pairs = pairs[:1]

    pair_ids = [p["id"] for p in target_pairs]
    methods = ["baseline", "astdiff", "astdiff_v2"]
    print(
        f"Evaluating {len(target_pairs)} pair(s): {pair_ids} "
        f"(mock={mock}, runs={runs}, skip_existing={skip_existing})\n"
    )

    last_summary = None
    for run_idx in range(1, runs + 1):
        outputs_dir = work_root / ("outputs" if runs == 1 else f"outputs_run{run_idx}")
        if runs > 1:
            print("\n" + "#" * 70)
            print(f"RUN {run_idx}/{runs} -> {outputs_dir}")
            print("#" * 70)

        for p in target_pairs:
            pid = p["id"]
            print(f"\n--- Generating Tests for {pid} (run {run_idx}/{runs}) ---")

            baseline_test = outputs_dir / "baseline" / pid / "test_generated.py"
            if skip_existing and is_valid_generated_test(baseline_test):
                print(f"[Skip] {pid} [baseline] valid file exists ({baseline_test.stat().st_size} bytes)")
            else:
                run_baseline_for_pair(p, work_root, mock=mock, outputs_dir=outputs_dir)

            v1_test = outputs_dir / "astdiff" / pid / "test_generated.py"
            if skip_existing and is_valid_generated_test(v1_test):
                print(f"[Skip] {pid} [astdiff] valid file exists ({v1_test.stat().st_size} bytes)")
            else:
                run_pipeline_for_pair(p, work_root, mock=mock, version="v1", outputs_dir=outputs_dir)

            v2_test = outputs_dir / "astdiff_v2" / pid / "test_generated.py"
            if skip_existing and is_valid_generated_test(v2_test):
                print(f"[Skip] {pid} [astdiff_v2] valid file exists ({v2_test.stat().st_size} bytes)")
            else:
                run_pipeline_for_pair(p, work_root, mock=mock, version="v2", outputs_dir=outputs_dir)

        print(f"\n--- Running Differential Pytest Executions (run {run_idx}/{runs}) ---")
        rows = aggregate_experiment_results(pair_ids, methods, outputs_dir=outputs_dir)
        for r in rows:
            print(
                f" -> {r['pair_id']} [{r['method']}]: label={r['label']} "
                f"(After: {r['n_pass_after']}/{r['n_tests']}, Before Fail: {r['n_fail_before']}, "
                f"Discriminating: {r['discriminating_tests']}, Smells: {r['n_smells']})"
            )

        if run_all:
            print(f"\n--- Aggregating Metrics & Test Smells (run {run_idx}/{runs}) ---")
            if runs > 1:
                last_summary = export_results(
                    rows,
                    work_root / "results",
                    csv_name=f"results_v2_run{run_idx}.csv",
                    summary_name=f"summary_run{run_idx}.json",
                )
            else:
                last_summary = export_results(rows, work_root / "results", csv_name="results_v2.csv")
        else:
            print("\n--- Single-Pair Verification Complete (global results/*.csv preserved) ---")
            last_summary = rows

        if runs > 1 and run_idx == runs:
            print(f"\n--- Syncing final run (outputs_run{run_idx}) to {work_root / 'outputs'} and generated_tests ---")
            sync_run_to_canonical(outputs_dir, work_root, pair_ids, methods)
            if run_all:
                last_summary = export_results(rows, work_root / "results", csv_name="results_v2.csv")

    if run_tv3_eval:
        run_tv3_evaluation(work_root / "generated_tests", work_root / "tv3_eval", tv3_root)

    print("\n" + "=" * 70)
    print("EXPERIMENT EXECUTION COMPLETE")
    print("=" * 70)
    return last_summary


def main():
    parser = argparse.ArgumentParser(description="Run TV4 + TV3 End-to-End Pipeline")
    parser.add_argument("--pair", type=str, help="Specific pair ID (e.g. P01_late_checkout_fee)")
    parser.add_argument("--all", action="store_true", help="Run on all 15 pairs")
    parser.add_argument("--mock", action="store_true", help="Run with mock LLM responses (no API key required)")
    parser.add_argument("--runs", type=int, default=1, help="Number of experiment runs (default: 1)")
    parser.add_argument(
        "--inputs",
        type=str,
        default=str(DEFAULT_INPUTS_PATH),
        help="Path to TV3's llm_inputs.jsonl",
    )
    parser.add_argument(
        "--output-root",
        type=str,
        default="",
        help="Optional directory to write outputs/, generated_tests/, results/, tv3_eval/ (keeps repo clean)",
    )
    parser.add_argument(
        "--run-tv3-eval",
        action="store_true",
        help="Also execute TV3 drift_eval.py and run_smells.py over generated_tests/",
    )
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="Skip pair/method if a valid test_generated.py (> 50 bytes, no '(mock)') already exists",
    )
    args = parser.parse_args()

    if args.runs < 1:
        parser.error("--runs must be >= 1")

    run_experiment(
        target_pair=args.pair,
        run_all=args.all,
        mock=args.mock,
        runs=args.runs,
        skip_existing=args.skip_existing,
        inputs_path=Path(args.inputs),
        output_root=Path(args.output_root) if args.output_root else None,
        run_tv3_eval=args.run_tv3_eval,
    )


if __name__ == "__main__":
    main()
