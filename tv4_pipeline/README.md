# TV4 – LLM test-generation pipeline

Author: TV4 – Diễn (LLM Pipeline & Test Smell Engineer). Integrated into this repository by TV3 on 24/12/2026 from TV4's handover package `pipeline_hoan_chinh`.

The pipeline reads TV3's LLM inputs (`../experiments/extraction/llm_inputs.jsonl`) and generates one pytest suite per pair with three configurations:

| Configuration | Folder name | What the model sees |
|---|---|---|
| Baseline | `baseline` | After code only |
| ΔAST v1 | `delta_ast` | Stage 1: ΔAST slice → behavior rationale; Stage 2: rationale + signature → pytest |
| ΔAST v2 | `delta_ast_v2` | Same two stages with the revised v2 prompts |

## Layout

```
tv4_pipeline/
├── run_pipeline.py          # orchestrator: generate → differential run → metrics → TV3 drift_eval/run_smells
├── run_all.ps1              # one-command wrapper for Windows PowerShell
├── requirements.txt         # google-genai, pytest, pytest-timeout, pandas, matplotlib
├── .env.example             # template only; no real key
├── src/
│   ├── llm_client.py        # Gemini wrapper: temperature 0.0, timeout 60 s, 4 retries, backoff 5/15/30/60 s
│   ├── baseline.py          # baseline configuration
│   ├── pipeline_2stage.py   # ΔAST v1 and v2 (two stages)
│   ├── runner.py            # differential Before/After execution in a temporary directory
│   ├── metrics.py           # per-run CSV/JSON summary; smells via TV3 smell_detector.py
│   └── prompts/             # baseline.txt, stage1_rationale(_v2).txt, stage2_pytest(_v2).txt
├── results/                 # TV4's own metrics for the three real runs of 28/11/2026
│   ├── results_v2_run{1,2,3}.csv   # 45 rows per run (15 pairs × 3 configurations)
│   ├── summary_run{1,2,3}.json
│   ├── results_v2.csv       # copy of run 3 (identical SHA-256), written by the script
│   └── summary.json         # same values as summary_run3.json
└── docs/
    ├── TV4_KET_QUA_VA_BAN_GIAO.md      # TV4's audit of the 135 runs and model settings (Vietnamese)
    └── README_original_package_vi.md   # README of the original handover package (Vietnamese)
```

The generated suites themselves are in `../experiments/generated_tests/run{1,2,3}/`.

## Run settings of the reported experiment

- Date: 28/11/2026, three independent runs, 15 pairs × 3 configurations = 135 suites.
- Model: `gemini-3.5-flash-lite`, set through the `GEMINI_MODEL` environment variable. The code default (`gemini-3.8-flash`) was not used.
- No fallback to another model and no fallback to mock output. Mock output is produced only when `--mock` is passed explicitly.
- Limitation stated by TV4: the model name is printed to stdout but not written to the result files, so it is documented by the run configuration, not by a field on disk.

## Consistency with TV3's evaluation

TV4 labels each suite with `valid_regression`, `semantic_drift`, `invalid_on_after`, or `syntax_error`. TV3 classifies the same suites with `drift_eval.py` as DETECT, NEUTRAL, BROKEN, or OTHER. Checked on 24/12/2026, the two agree on all 135 suites:

| TV4 label | TV3 outcome | Run 1 | Run 2 | Run 3 |
|---|---|---|---|---|
| valid_regression | DETECT | 34 | 32 | 37 |
| semantic_drift | NEUTRAL | 0 | 2 | 3 |
| invalid_on_after | BROKEN | 11 | 11 | 4 |
| syntax_error | OTHER | 0 | 0 | 1 |

TV4's `regression_catch_rate_percent` therefore equals the DETECT rate in TABLE IV. The 135 test files in TV4's package also match the files in `experiments/generated_tests/` (same content for all 135; Git normalizes line endings to LF in the repository, so byte hashes differ from TV4's Windows copies only by line endings).

## Running the pipeline

The pipeline finds `../tv3_astdiff/` and `../experiments/extraction/llm_inputs.jsonl` automatically. Always write to a separate output folder so the committed results stay unchanged.

```bash
pip install -r requirements.txt

# Smoke test without an API key (mock output, one pair)
python run_pipeline.py --pair P01_late_checkout_fee --mock --output-root _tmp_mock --run-tv3-eval

# Real run (needs a Gemini API key in the environment)
export GEMINI_API_KEY=...            # never commit this value
export GEMINI_MODEL=gemini-3.5-flash-lite
python run_pipeline.py --all --runs 3 --output-root _repro_real --run-tv3-eval
```

PowerShell: `.\run_all.ps1 -Mock -All -OutputRoot _tmp_mock` or `.\run_all.ps1 -All -Runs 3 -OutputRoot _repro_real`.

A new real run will not reproduce the committed suites exactly, because the model's output varies between calls. The committed suites are the ones evaluated in the paper; `../reproduce.sh` re-evaluates them without any API call.

## Not included

- `.env` and any API key.
- The raw model responses (`raw_*.txt`) and Stage 1 rationales of the three runs (`outputs_run1..3/` in TV4's package, 450 files). They can be added to `tv4_pipeline/outputs_run{1,2,3}/` without code changes.
- TV4's pilot files from before the real runs and TV4's read-only copy of the TV3 data (the TV3 data is already in `../tv3_astdiff/`).
