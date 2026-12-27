# AST-Diff Augmented LLM-Based Regression Test Generation for Requirement-Driven Software Evolution: A Pilot Study

Research artifacts for SE113, Group 12 (N12), UIT – VNU-HCM. The completed experiment is a Python pilot with 135 suites. A controlled follow-up (P0) is awaiting group approval. No live P0 results are included in this revision.

[Protocol](docs/p0/protocol.md) · [Freeze record](docs/p0/freeze.md) · [Evaluation environment](docs/p0/evaluation_env.md) · [Review response](docs/p0/response.md) · [Pair provenance](docs/p0/pair_provenance.csv) · [Sources](docs/p0/references.md)

The paper numbers its tables I–VII. Use the table content to match older scripts and archived files. I covers research gaps, II the P01 example, III change categories, IV extraction, V suite outcomes, VI McNemar and VII test smells. The charts stored with pilot logs have separate file names and are not the two method figures in the revised paper.

| Member | Role | Content in this repo |
|---|---|---|
| Vy | Literature and qualitative review | Source notes and failure rubric |
| An Thùy | Study protocol and paper | Planning, approval record and review response |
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
│   │   ├── run_extraction.py     # batch ΔAST + line-diff comparison (Table IV) + LLM inputs
│   │   ├── drift_eval.py         # differential Before/After execution → DETECT/NEUTRAL/BROKEN/OTHER (Section IV.C)
│   │   ├── smell_detector.py     # static pytest test-smell detector, 11 smell types
│   │   ├── run_smells.py         # smells for every method folder
│   │   ├── aggregate_runs.py     # Tables V–VII, paired tests and archived plots
│   │   ├── per_pair_table.py     # per-pair outcome table (P01–P15 × runs × methods)
│   │   ├── report_tables.py      # same tables for a single run
│   │   ├── plot_results.py       # single-run figures
│   │   ├── p0_eval.py            # P0: plan-driven Before/After evaluation, strict hits, any_hit, size, smells
│   │   └── aggregate_p0.py       # P0: summary, paired contrasts (McNemar, Holm), cluster bootstrap D−B
│   └── tests/                    # extractor and P0 scoring tests
├── tv4_pipeline/                 # TV4: test generation with Gemini (see tv4_pipeline/README.md)
│   ├── run_pipeline.py, run_all.ps1
│   ├── src/                      # llm_client, baseline, pipeline_2stage (ΔAST v1/v2), runner, metrics
│   ├── src/prompts/              # pilot and P0 templates
│   └── results/                  # TV4's metrics for runs 1–3 (CSV + JSON)
└── experiments/
    ├── extraction/               # ΔAST slices (txt + json), extraction_summary.csv, llm_inputs.jsonl, observed probe outputs
    ├── generated_tests/run{1,2,3}/{baseline,delta_ast,delta_ast_v2}/P01…P15/test_*.py
    └── evaluation/
        ├── run{1,2,3}/           # drift_summary.json, drift_per_test.csv, smells_summary.json
        ├── tables_runs.md        # pilot outcome, smell and McNemar tables
        ├── per_pair_outcomes.csv # outcome of every pair, run, and method
        ├── fig_outcomes_runs.*   # archived pilot outcomes
        ├── fig_smells_runs.*     # archived smell plot
        └── diagnosis_non_detect.txt  # why each non-DETECT suite failed (one line per case)
```

## Reproduce

```bash
pip install -r requirements.txt
./reproduce.sh
```

Use an isolated, credential-free evaluation environment. The pilot script rebuilds data, reruns saved suites on both versions and produces extraction, suite, statistical and smell summaries. Extraction timing and figure rendering can vary across machines.

## Controlled follow-up (P0, pre-live)

The [schedule](experiments/p0/plan.jsonl) covers 315 slots plus 45 shared rationales on the same development set. Compare D−B on suite DETECT. See the [handoff contract](docs/p0/handshake.md) and [review rubric](docs/p0/failure_rubric.md). On a complete r2 checkout with dependencies installed, run the following offline checks.

```bash
python docs/p0/check_freeze.py
python -m pytest -q tv3_astdiff/tests tv4_pipeline/tests
python tv4_pipeline/run_p0.py --plan experiments/p0/plan.jsonl --dry-run
```

Keep dry output separate. Only proceed with generation after the group completes the freeze record. Score saved suites in an isolated copy using [evaluation_env.md](docs/p0/evaluation_env.md). The default scoring output is `experiments/p0/evaluation_repro/`. Retain a reviewed reference under `experiments/p0/evaluation/` for comparison.

For P0 a strict hit is a failed check on Before and a pass on After for the same test. An unmet pytest.raises expectation counts as a failed check. Runtime errors do not. Historical pilot labels stay unchanged. Use paired statuses or strict_hit for the pilot audit because the old per-test verdict includes four error-to-pass transitions. Legacy labels and file names do not establish semantic drift or independent oracle validity.

## Dataset (Section IV.A)

The authors constructed 15 Python pairs from HMS Business Rules v1.2. The decision log records earlier behavior for P05, P10 and P14. Related entries for P11 and P15 omit the earlier formula. The remaining ten Before behaviors were constructed for this study. No pair is a mined commit. The 45 probes compare observed outputs, with 22 differences and at least one difference in every pair. See Table III for the edit categories.

## Pilot results

**ΔAST extraction (Table IV).** 22 edits (12 pairs need a single edit); 0 spurious edits from cosmetic changes; a line diff has 58 non-blank changed lines, 11 (19.0%) of them cosmetic noise; the changed function is localized in 15/15 pairs.

**Regression effectiveness (Table V).** Each suite is run on both versions, and each pair falls into exactly one outcome (mean of 3 runs, N = 15):

| Method | DETECT | NEUTRAL | BROKEN | OTHER |
|---|---|---|---|---|
| Baseline | 64.4% | 4.4% | 28.9% | 2.2% |
| ΔAST v1 | 82.2% | 2.2% | 15.6% | 0.0% |
| ΔAST v2 | 82.2% | 4.4% | 13.3% | 0.0% |

Post hoc, the baseline reached any-hit in 41 of 45 slots (41 of 44 observable), v1 in 42/45 and v2 in 38/45. BROKEN with hit was 12/13, 5/7 and 1/6.

The exact McNemar test (Table VI) (DETECT vs. not DETECT, paired by pair) is not significant in any run (p ≥ 0.125). The pilot cannot isolate an effect of ΔAST.

**Test smells (Table VII).** Smell Density: Baseline 1.10, ΔAST v1 0.06, ΔAST v2 0.00 per test function. The detector checks 11 smell types. Only Assertion Roulette, Magic Number Test, and Conditional Test Logic occurred; Eager Test and the other seven had zero instances.

## Notes for interpretation

- **Generated suites:** produced by TV4 with `gemini-3.5-flash-lite` (temperature 0.0) on 28/11/2026 in three repeated runs, 135 suites in total. TV4's own labels (`tv4_pipeline/results/`) agree with TV3's DETECT/NEUTRAL/BROKEN/OTHER classification on all 135 suites. Before evaluation, TV3 verified that none of the files matches the offline mock fixtures of the generator, that v1 and v2 differ, and that the runs differ. One suite (`run3/baseline/P12`) contains a syntax error produced by the model. It is kept unchanged and classified as OTHER.
- **Failure diagnosis.** P03 contained discriminating tests in three BROKEN baseline suites. P06 and P10 illustrate argument-contract issues. These examples do not identify a single cause.
- **Confounding.** The baseline received After only. Inputs, stage count, prompt rules and suite size varied together. The v2 prompt restricted numeric literals in assertions. Flags measure specific detector patterns.
- **Generalization.** These 15 development pairs were reused for tuning and repeated runs. No independent business oracle, held-out benchmark or multi-language evidence is claimed.

## References

- J.-R. Falleri et al., "Fine-grained and accurate source code differencing," ASE 2014. (GumTree)
- B. Fluri et al., "Change distilling: Tree differencing for fine-grained source code change extraction," IEEE TSE, 2007. (ChangeDistiller)
- A. Peruma et al., "tsDetect: An open source test smells detection tool," ESEC/FSE 2020.
- T. Wang et al., "PyNose: A test smell detector for Python," ASE 2021.
