# AST-Diff Augmented Code Comprehension: Mitigating Semantic Drift in AI-Assisted Regression Test Generation

Research artifacts of **SE113 – Software Verification & Validation, Group 12 (N12), UIT – VNU-HCM**.
This repository holds the dataset, tools, generated test suites, and evaluation results behind Sections III.A, IV.A, and V.A of the proposal.

| Member | Role | Content in this repo |
|---|---|---|
| TV3 – Võ Thành Đạt | AST-Diff & Dataset Engineer | `tv3_astdiff/` (dataset, ΔAST extractor, evaluator, smell detector), `experiments/extraction/`, `experiments/evaluation/` |
| TV4 – Diễn | LLM Pipeline & Test Smell Engineer | `tv4_pipeline/` (generation pipeline, prompts, TV4's per-run metrics), `experiments/generated_tests/` (135 suites generated with Gemini) |

## Repository layout

```
.
├── reproduce.sh                  # one command: regenerate every TV3 number, table and figure (pilot)
├── reproduce_p0.sh               # P0 (A–G): re-evaluate the saved suites, no API call
├── requirements.txt              # pytest, matplotlib (no network or API key needed to reproduce)
├── tv3_astdiff/
│   ├── dataset/
│   │   ├── build_dataset.py      # generates the 15 Before/After pairs
│   │   └── pairs/P01…P15/        # before.py, after.py, meta.json (BR id, change category, entry, probes)
│   ├── src/
│   │   ├── delta_ast.py          # Syntax-Guided Change Slicing (Section III.A)
│   │   ├── validate_dataset.py   # every pair must show an observable behavior change (Section IV.A)
│   │   ├── run_extraction.py     # batch ΔAST + line-diff comparison (Table III) + LLM inputs
│   │   ├── drift_eval.py         # differential Before/After execution → DETECT/NEUTRAL/BROKEN/OTHER (Section IV.C)
│   │   ├── smell_detector.py     # static pytest test-smell detector, 11 smell types
│   │   ├── run_smells.py         # smells for every method folder
│   │   ├── aggregate_runs.py     # Tables IV–V, exact McNemar test, Fig. 2–3
│   │   ├── per_pair_table.py     # per-pair outcome table (P01–P15 × runs × methods)
│   │   ├── report_tables.py      # same tables for a single run
│   │   └── plot_results.py       # single-run figures
│   │   ├── p0_eval.py            # P0: plan-driven Before/After evaluation, strict hits, any_hit, size, smells
│   │   └── aggregate_p0.py       # P0: summary, paired contrasts (McNemar, Holm), cluster bootstrap D−B
│   └── tests/                    # 8 extractor self-tests + 11 tests of the P0 scoring rules
├── tv4_pipeline/                 # TV4: test generation with Gemini (see tv4_pipeline/README.md)
│   ├── run_pipeline.py, run_all.ps1
│   ├── src/                      # llm_client, baseline, pipeline_2stage (ΔAST v1/v2), runner, metrics
│   ├── src/prompts/              # the 5 prompts used in the experiment
│   └── results/                  # TV4's metrics for runs 1–3 (CSV + JSON)
└── experiments/
    ├── extraction/               # ΔAST slices (txt + json), extraction_summary.csv, llm_inputs.jsonl, probe ground truth
    ├── generated_tests/run{1,2,3}/{baseline,delta_ast,delta_ast_v2}/P01…P15/test_*.py
    └── evaluation/
        ├── run{1,2,3}/           # drift_summary.json, drift_per_test.csv, smells_summary.json
        ├── tables_runs.md        # TABLE IV and TABLE V, McNemar results
        ├── per_pair_outcomes.csv # outcome of every pair, run, and method
        ├── fig_outcomes_runs.*   # Fig. 2
        ├── fig_smells_runs.*     # Fig. 3
        └── diagnosis_non_detect.txt  # why each non-DETECT suite failed (one line per case)
```

## Reproduce

```bash
pip install -r requirements.txt
./reproduce.sh
```

The script rebuilds the 15 pairs, validates them, runs the extractor self-tests, recomputes Table III, re-executes all 135 generated suites against both versions, and regenerates Tables IV–V, Fig. 2–3, and the per-pair table. All tables and all CSV/JSON results match the committed files byte for byte. Only the extraction timings (`extraction_ms`, `max_extraction_ms`) and the figure files (PNG/PDF, which depend on the matplotlib version and fonts) may differ between machines. Python ≥ 3.10.

## P0 ablation (A–G), in progress

The pilot above is kept unchanged. P0 runs seven configurations (A: After only; B: Before + After; C: B + unified diff; D: B + ΔAST; E: D + rationale; F: rationale + signature; G: F without anti-smell rules) on the same 15 pairs, three runs each (315 planned slots in `experiments/p0/plan.jsonl`; primary contrast D − B).

- `python3 tv3_astdiff/src/run_extraction.py tv3_astdiff/dataset/pairs experiments/p0/extraction --p0` writes the generator input (`id, entry, before_code, after_code, line_diff, delta_ast`; no probes or expected values).
- `bash reproduce_p0.sh` scores every slot from the saved suites in `experiments/p0/generated_tests/run{r}/{arm}/{pair}/test_generated.py` and writes `per_test.csv`, `per_suite.csv`, `summary.csv`, `contrasts.csv`, `primary_d_minus_b.json`, `tables_p0.md`.
- Scoring: a test is a hit only for an assertion failure on Before and a pass on After; `any_hit` is reported for every suite, including BROKEN ones. The pilot logs now carry the same `strict_hit` column; their `verdict` column and all pilot tables are unchanged.

## Dataset (Section IV.A)

- **15 Before/After pairs** of Python functions written by the authors from the business rules (v1.2) of our course system under test, a Hotel Management System (HMS). The After version implements the current rule; the Before version is an earlier form of the rule. For 3 pairs (P05, P10, P14) that earlier form is a revision recorded in the rules' decision log; for the others it was written for the dataset. The pairs are not mined from open-source commits.
- **Change categories:** relational operator, constant, new branch or guard, `else` → `elif`, statement insertion, formula, loop restructuring, data structure, library call (Table II).
- **Validity check:** each pair has 3 boundary-value probes from the business rules; a pair is kept only if at least one probe gives a different output on Before and After. Result: 15/15 pairs valid, 22/45 probes differ (`experiments/extraction/dataset_ground_truth.csv`).

## Results

**ΔAST extraction (Table III).** 22 edits (12 pairs need a single edit); 0 spurious edits from cosmetic changes; a line diff has 58 non-blank changed lines, 11 (19.0%) of them cosmetic noise; the changed function is localized in 15/15 pairs.

**Regression effectiveness (TABLE IV).** Each suite is run on both versions, and each pair falls into exactly one outcome (mean of 3 runs, N = 15):

| Method | DETECT | NEUTRAL | BROKEN | OTHER |
|---|---|---|---|---|
| Baseline | 64.4% | 4.4% | 28.9% | 2.2% |
| ΔAST v1 | 82.2% | 2.2% | 15.6% | 0.0% |
| ΔAST v2 | 82.2% | 4.4% | 13.3% | 0.0% |

The exact McNemar test (DETECT vs. not DETECT, paired by pair) is not significant in any run (p ≥ 0.125). The difference is an observed trend on a pilot sample.

**Test smells (TABLE V).** Smell Density: Baseline 1.10, ΔAST v1 0.06, ΔAST v2 0.00 per test function. The detector checks 11 smell types. Only Assertion Roulette, Magic Number Test, and Conditional Test Logic occurred; Eager Test and the other seven had zero instances.

## Notes for interpretation

- **Generated suites:** produced by TV4 with `gemini-3.5-flash-lite` (temperature 0.0) on 28/11/2026 in three independent runs, 135 suites in total. TV4's own labels (`tv4_pipeline/results/`) agree with TV3's DETECT/NEUTRAL/BROKEN/OTHER classification on all 135 suites. Before evaluation, TV3 verified that none of the files matches the offline mock fixtures of the generator, that v1 and v2 differ, and that the runs differ. One suite (`run3/baseline/P12`) contains a syntax error produced by the model. It is kept unchanged and classified as OTHER.
- **Failure diagnosis:** every non-DETECT case was inspected (`diagnosis_non_detect.txt`). All are genuine test errors, none are harness artifacts. Type errors (P06, P10) occur only in the pipeline, consistent with Stage 2 seeing only the function signature.
- **Confounders:** baseline suites are 2–5× larger; the Stage 2 prompt forbids numeric literals in asserts, which affects the Magic Number Test count. A manual check of 20 real test functions found the detector's labels consistent with its definitions in 20/20 cases.
- **Limitations:** 15 constructed pairs from a single system; three runs reuse the same pairs, so runs are not independent samples.

## References

- J.-R. Falleri et al., "Fine-grained and accurate source code differencing," ASE 2014. (GumTree)
- B. Fluri et al., "Change distilling: Tree differencing for fine-grained source code change extraction," IEEE TSE, 2007. (ChangeDistiller)
- A. Peruma et al., "tsDetect: An open source test smells detection tool," ESEC/FSE 2020.
- T. Wang et al., "PyNose: A test smell detector for Python," ASE 2021.
