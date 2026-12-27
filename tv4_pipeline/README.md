# TV4 – LLM test-generation pipeline

Author: TV4 – Diễn (LLM Pipeline & Test Smell Engineer).

This directory contains **two separated tracks**:
1. **Historical Pilot (135 suites, preserved unchanged)**: `run_pipeline.py` (3 configurations × 15 pairs × 3 runs = 135 suites, evaluated against `../experiments/evaluation/`).
2. **P0 Controlled Ablation (315 test slots + 45 shared rationales)**: `run_p0.py` (7 configurations A–G × 15 pairs × 3 runs = 315 slots). **Official P0 evaluation is performed by TV3's `../tv3_astdiff/src/p0_eval.py`**, NOT TV4's pilot `runner.py` (which stops early when After fails and must not be used for P0 `any_hit` or suite outcomes).

---

## Track 1: P0 Ablation (`run_p0.py`, Arms A–G)

Reads `../experiments/p0/plan.jsonl` (315 ordered slots) and `../experiments/p0/extraction/llm_inputs.jsonl` (15 whitelisted pairs).

| Arm | Stage 1 (shared per `(run, pair)`) | Stage 2 Inputs (`test_base.txt`) |
|---|---|---|
| `A` | — | `after_code` + `anti_smell` |
| `B` | — | `before_code` + `after_code` + `anti_smell` |
| `C` | — | `before_code` + `after_code` + `line_diff` + `anti_smell` (no ΔAST) |
| `D` | — | `before_code` + `after_code` + `delta_ast` + `anti_smell` |
| `E` | `before_code` + `after_code` + `delta_ast` | `before_code` + `after_code` + `delta_ast` + `rationale` + `anti_smell` |
| `F` | (shared with E/G) | `after` signatures/docstrings (bodies stripped) + `rationale` + `anti_smell` |
| `G` | (shared with E/F) | Same as `F`, omitting the `anti_smell` rules block |

### P0 Commands (run from repository root)

```bash
# 1. Run unit & integration checks
python -m pytest -q tv4_pipeline/tests

# 2. Offline dry-run (renders all 315 prompts + 45 Stage-1 prompts into experiments/p0/_dry_run/)
python tv4_pipeline/run_p0.py --plan experiments/p0/plan.jsonl --inputs experiments/p0/extraction/llm_inputs.jsonl --dry-run

# 3. Live run (requires explicit --model or GEMINI_MODEL and GEMINI_API_KEY in env; no fallback)
python tv4_pipeline/run_p0.py --plan experiments/p0/plan.jsonl --inputs experiments/p0/extraction/llm_inputs.jsonl --live --model gemini-3.5-flash-lite

# 4. Resume an interrupted run (same command plus --resume)
python tv4_pipeline/run_p0.py --plan experiments/p0/plan.jsonl --inputs experiments/p0/extraction/llm_inputs.jsonl --live --model gemini-3.5-flash-lite --resume
```

Run policy:

- **No overwriting.** `--live` refuses to start if the output folder already holds results; use `--resume`, or a new `--out-root` for a new batch.
- **Same configuration on `--resume`.** Model, temperature, thinking level, token limits, timeout, retry policy, and the hashes of the plan, inputs, prompts and prompt-building code must match `run_config.json`.
- **No re-sampling.** Only missing slots and transient, quota or configuration errors are tried again. A truncated or blocked response, a response without a code block, or a response still empty after 4 attempts is final (`error_class: "response"`).
- **Pacing.** Live requests start at least 4.5 s apart (`--min-interval`), below 15 requests per minute. It does not change prompts or model settings and may differ on `--resume`.
- **Early stop (exit code 3).** The run stops, leaving the other slots untouched, when the quota is exhausted, on a key/model/request error, or after 3 consecutive slots with transient failures.
- **Smoke test.** A live trial must not be part of P0: use `--limit 3 --out-root _tmp_p0_smoke` (ignored by Git).

After the live run, count calls, retries, tokens and cost for the paper (prices in USD per 1M tokens, taken from the provider's price list on the run date):

```bash
python tv4_pipeline/summarize_requests.py experiments/p0/requests.jsonl --price-in <X> --price-out <Y>
```

P0 outputs under `--out-root` (default `experiments/p0/`, or `experiments/p0/_dry_run/` in `--dry-run` mode):
- `generated_tests/run{run}/{arm}/{pair}/test_generated.py`
- `rationales/{rationale_id}.md`
- `logs/{slot_id}/` (prompts and raw responses, kept outside `generated_tests/`)
- `run_config.json` (configuration, file hashes, Python and package versions)
- `requests.jsonl` (one record per attempt: requested model, `model_version`, `finish_reason`, tokens, time, hashes, error; E/F/G records carry `rationale_hash`). Records with `"propagated": true` are copies of a Stage 1 failure for `p0_eval.py`; exclude them when counting API calls.

---

## Track 2: Historical Pilot (`run_pipeline.py`, 135 suites)

The historical pilot reads TV3's pilot inputs (`../experiments/extraction/llm_inputs.jsonl`) and generates one pytest suite per pair with three configurations:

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

- Date: 28/11/2026, three repeated runs over the same pairs, 15 pairs × 3 configurations = 135 suites.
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
