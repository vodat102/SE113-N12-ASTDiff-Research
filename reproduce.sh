#!/usr/bin/env bash
# Reproduce every TV3 number in the paper (Tables II-V, Fig. 2-3) from the files in this repo.
# Needs Python 3.10+, pytest, matplotlib (pip install -r requirements.txt). No network, no API key.
set -euo pipefail
export PYTHONUTF8=1   # UTF-8 on Windows too (the ΔAST slices contain non-ASCII characters)
# Use "python3" when it works, otherwise "python" (Windows venv / Git Bash)
if python3 -c "import sys" >/dev/null 2>&1; then PY=python3; else PY=python; fi
cd "$(dirname "$0")/tv3_astdiff"
X=../experiments/extraction
E=../experiments/evaluation
G=../experiments/generated_tests

echo "[1/5] Build the 15 Before/After pairs and check every pair has an observable change"
$PY dataset/build_dataset.py
$PY src/validate_dataset.py dataset/pairs "$X/dataset_ground_truth.csv"

echo "[2/5] Self-tests (ΔAST extractor and P0 scoring rules)"
$PY -m pytest -q tests

echo "[3/5] ΔAST extraction + line-diff comparison (Table III) + LLM inputs for the generator"
$PY src/run_extraction.py dataset/pairs "$X" > "$X/delta_ast_all.txt"

echo "[4/5] Differential Before/After execution and test smells, per run"
for run in run1 run2 run3; do
  $PY src/drift_eval.py "$G/$run" dataset/pairs "$E/$run"
  $PY src/run_smells.py "$G/$run" dataset/pairs "$E/$run" > /dev/null
done

echo "[5/5] Aggregate over runs: Tables IV-V, McNemar, Fig. 2-3, per-pair table"
$PY src/aggregate_runs.py "$E" "$E/run1" "$E/run2" "$E/run3" > /dev/null
$PY src/per_pair_table.py "$E/per_pair_outcomes.csv" "$E/run1" "$E/run2" "$E/run3"
echo "Done. See experiments/evaluation/tables_runs.md"
