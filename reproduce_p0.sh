#!/usr/bin/env bash
# Re-evaluate the saved P0 suites (configurations A-G) without calling any LLM API.
# Reads experiments/p0/plan.jsonl and experiments/p0/generated_tests/, runs every suite on
# Before and After, counts smells, aggregates, and compares with the committed tables.
#   bash reproduce_p0.sh [OUT_DIR]        default OUT_DIR: experiments/p0/evaluation_repro
set -euo pipefail
export PYTHONUTF8=1
if python3 -c "import sys" >/dev/null 2>&1; then PY=python3; else PY=python; fi
# the evaluation environment never needs an API key
unset GEMINI_API_KEY GOOGLE_API_KEY OPENAI_API_KEY 2>/dev/null || true
ROOT="$(cd "$(dirname "$0")" && pwd)"
P0="$ROOT/experiments/p0"
OUT="${1:-$P0/evaluation_repro}"
case "$OUT" in /*) ;; *) OUT="$ROOT/$OUT" ;; esac
cd "$ROOT/tv3_astdiff"

echo "[1/4] Self-tests (ΔAST extractor + P0 evaluator rules)"
$PY -m pytest -q -p no:cacheprovider tests

echo "[2/4] P0 inputs: llm_inputs.jsonl with before_code and line_diff"
$PY src/run_extraction.py dataset/pairs "$OUT/extraction" --p0 > /dev/null
if [ -f "$P0/extraction/llm_inputs.jsonl" ]; then
  cmp -s "$OUT/extraction/llm_inputs.jsonl" "$P0/extraction/llm_inputs.jsonl" \
    && echo "      llm_inputs.jsonl identical to the committed file" \
    || { echo "      llm_inputs.jsonl DIFFERS from the committed file"; exit 1; }
fi

echo "[3/4] Differential execution of every planned slot (Before and After)"
REQ=()
[ -f "$P0/requests.jsonl" ] && REQ=(--requests "$P0/requests.jsonl")
$PY src/p0_eval.py --plan "$P0/plan.jsonl" --tests "$P0/generated_tests" --pairs dataset/pairs \
    --out "$OUT" "${REQ[@]}" --jobs 2

echo "[4/4] Tables, paired contrasts, bootstrap"
$PY src/aggregate_p0.py "$OUT"

if [ -d "$P0/evaluation" ] && [ "$OUT" != "$P0/evaluation" ]; then
  status=0
  for f in per_suite.csv summary.csv contrasts.csv primary_d_minus_b.json; do
    if [ -f "$P0/evaluation/$f" ]; then
      if cmp -s "$OUT/$f" "$P0/evaluation/$f"; then echo "SAME  $f"; else echo "DIFF  $f"; status=1; fi
    fi
  done
  exit $status
fi
echo "Done. See $OUT/tables_p0.md"
