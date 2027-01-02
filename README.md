# Disentangling Code Changes and Behavioral Rationales in LLM-Based Regression Test Generation

SE113, Group 12 (N12), UIT – VNU-HCM. The repository includes the original 135-suite Python pilot, the 315-suite controlled HMS study (P0) and the held-out Python study (P1). Arm identifiers differ between P0 and P1.

- [P1 study and replay instructions](experiments/p1/README.md) · [Results](experiments/p1/evidence/tables.md) · [Evidence map](experiments/p1/docs/TRACEABILITY.md)
- [P0 results](experiments/p0/evaluation/tables_p0.md)
- [Java AST-Diff extractor and separate development checks](tools/java-extractor/README.md)

P1 covers 19 changes across 19 Python projects, seven arms, three runs, and two models (798 scheduled suites). In the primary Gemini contrast, predicting behavior before generation yielded 32/57 DETECT suites and draft review yielded 22/57. The difference was +17.54 percentage points (95% project-clustered interval −2.04 to +37.12, p = .076). The two procedures share a two-stage limit. Token use can differ. DETECT measures discrimination between versions. Correctness against requirements needs independent evidence.

## Held-out study (P1)

Each cell counts DETECT suites out of 57. A–C write tests directly with both modules, both modules plus a textual diff, or both modules plus an AST slice. D–F first predict behavior under the corresponding context. G uses the two modules to draft and then review tests.

| Model | A | B | C | D | E | F | G |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gemini 3.5 Flash-Lite | 23 | 35 | 29 | 32 | 40 | 35 | 22 |
| GPT-OSS 120B | 19 | 29 | 34 | 30 | 27 | 38 | 21 |

Run from `experiments/p1` with the [specified environment](experiments/p1/README.md). These checks use saved evidence and need no model keys.

```sh
python -B replay_evidence.py
python -B replay_labels.py
python -B replay_rq3.py
```

See the [RQ3 review amendment](experiments/p1/docs/RQ3.md) for the scope of the targeted author review. Full pytest replay requires the private response archive. The Java check evaluates changed-method localization separately.

## Earlier HMS studies

The following sections preserve the P0 and pilot evidence. Table and section references below refer to the earlier HMS manuscript.

SE113, Team 12, UIT – VNU-HCM. The pilot evaluated **135 suites**. The controlled follow-up (P0) evaluated **315 suites** containing **945 cases** on the same 15 Python changes. The two experiments are reported separately.

**Start with the [P0 tables](experiments/p0/evaluation/tables_p0.md)** at the [paper snapshot](https://github.com/vodat102/SE113-N12-ASTDiff-Research/tree/83e6ed0a1e00117d1a6af7c8d1219faa4a6f624c/experiments/p0/evaluation). The primary comparison found no clear additional benefit of ΔAST once both versions were visible. D reached DETECT in 32/45 suites and B in 33/45.

[Protocol](docs/p0/protocol.md) · [Freeze record and deviations](docs/p0/freeze.md) · [Evaluation environment](docs/p0/evaluation_env.md) · [Pair provenance](docs/p0/pair_provenance.csv) · [Failure rubric](docs/p0/failure_rubric.md) · [Sources](docs/p0/references.md)

## Controlled study (P0)

Each run evaluated 15 matched Before/After pairs per arm. Every suite contained three cases after parameter expansion. A–F shared the style rules. E, F and G shared one Stage 1 rationale per pair and run, generated from both versions and ΔAST. F and G saw the After interface and rationale at Stage 2.

| Arm | Test generation input | Run 1 | Run 2 | Run 3 | DETECT / 45 | BROKEN | NEUTRAL | Any-hit / 45 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A | After | 10 | 8 | 10 | 28 | 0 | 17 | 28 |
| B | Before and After | 12 | 10 | 11 | 33 | 5 | 7 | 34 |
| C | B plus unified diff | 12 | 12 | 11 | 35 | 4 | 6 | 35 |
| D | B plus ΔAST | 12 | 10 | 10 | 32 | 6 | 7 | 33 |
| E | D plus rationale | 15 | 15 | 12 | 42 | 3 | 0 | 42 |
| F | After interface and rationale | 15 | 15 | 12 | 42 | 3 | 0 | 42 |
| G | F without style rules | 15 | 14 | 12 | 41 | 3 | 1 | 43 |

Run columns count DETECT suites. The 315 suites yielded **253 DETECT, 24 BROKEN, 38 NEUTRAL and 0 OTHER**. In all, 257 suites contained a strict hit, including four BROKEN suites. There were 278 strict hits across 945 cases.

- **Primary contrast D−B.** The observed difference was −2.2 percentage points (95% pair-cluster bootstrap interval −15.6 to +8.9, 10,000 resamples, seed 1203). Each two-sided exact McNemar test gave p = 1 before and after Holm correction across the three runs. Only five pair–run outcomes differed. The interval allows both benefit and harm.
- **Exploratory contrasts.** E, F and G recorded more DETECT suites than A–D in every run. None of the prespecified secondary contrasts reached p < 0.05 in any run. E and F tied overall but disagreed on four pairs in run 3. The design cannot separate the contribution of ΔAST to Stage 1 from that of the rationale.
- **Style rules.** F and G differed by one DETECT suite. The detector recorded zero flags in A–F and 82 flags on 79 of 121 functions in G (0.678 flags per function). These flags describe patterns covered by the detector. They cannot establish maintainability.

### Manual review of the 62 suites that missed DETECT

Two reviewers examined all 24 BROKEN and 38 NEUTRAL suites using the [failure rubric](docs/p0/failure_rubric.md). The following observations supplement the automated outcomes in [per_suite.csv](experiments/p0/evaluation/per_suite.csv). Counts refer to suites unless stated otherwise.

| Assertion pattern in BROKEN suites | Suites | Examples |
|---|---:|---|
| A boundary or calculation error produced an expectation that neither version met | 17 | Eight involved P11 age thresholds |
| The assertion matched Before and failed on After | 4 | P04 and P09, two each |
| Exact floating-point comparison or return-type mismatch | 3 | Two in P13 and one in P07 |
| **Total** | **24** | **28 cases failed an assertion on After** |

**Shared rationales.** Seven of the nine BROKEN suites in E, F and G repeated a mistaken expectation from the shared rationale. This count overlaps the categories above. In P10, run 3, all three arms expected a single room to be available for [2, 4) despite bookings covering [1, 3) and [3, 5). Both requested nights were occupied.

**Missed changes.** P10 accounted for 12 NEUTRAL suites and P15 for 10. The P10 suites in A–D used at most one booking. The P15 inputs had no surrounding whitespace or still satisfied the length rule after trimming.

The reproduction script checks execution results. The classifications above come from manual review of the saved tests and rationales. The review does not independently validate the underlying business rules.

### How scoring works

A strict hit matches a failed check on Before to a pass on After for the same pytest identifier. An unmet `pytest.raises` expectation counts as a failed check in P0. Runtime errors do not qualify. **Any-hit** records a hit even when a different case fails on After.

1. Unusable runs, such as missing reports or unmatched node IDs, receive OTHER with unknown hit status.
2. Any failure or error on After makes an evaluable suite BROKEN.
3. A suite that passes on After with at least one strict hit is DETECT.
4. A suite that passes on both versions is NEUTRAL. Remaining outcomes receive OTHER.

### Evidence and reproduction

| Paper | Archived evidence |
|---|---|
| Tables I–III | Study questions, worked example and [change provenance](docs/p0/pair_provenance.csv) |
| Tables IV–VII | [Pilot extraction](experiments/extraction/) and [pilot outcomes](experiments/evaluation/tables_runs.md) |
| Table VIII | [Summary](experiments/p0/evaluation/summary.csv) and [suite records](experiments/p0/evaluation/per_suite.csv) |
| Table IX | [Paired contrasts](experiments/p0/evaluation/contrasts.csv) and [primary interval](experiments/p0/evaluation/primary_d_minus_b.json) |
| Table X and Section V.B | [Case records](experiments/p0/evaluation/per_test.csv), [suite records](experiments/p0/evaluation/per_suite.csv) and [saved tests](experiments/p0/generated_tests/) |

The [generation schedule](experiments/p0/plan.jsonl), [configuration](experiments/p0/run_config.json) and [request log](experiments/p0/requests.jsonl) document the run on 27 December 2026. The model was `gemini-3.5-flash-lite` with temperature 0 and minimal reasoning. The 315 suites and 45 shared rationales required 376 calls, including 16 transient failures and 13 retries, with 220,215 input and 121,997 output tokens (about USD 0.37 at list prices, free tier). Three additional log entries reflect shared Stage 1 failures. Generation resumed after a network outage at 131 slots. A compatibility import was added after scoring. See [freeze record, Section 9](docs/p0/freeze.md) for details.

Use a disposable copy of the paper snapshot with dependencies installed. Follow the [offline evaluation instructions](docs/p0/evaluation_env.md) before executing generated Python. Disconnect networking and remove credentials. Run from the repository root.

```bash
REQUIRE_OFFLINE=1 bash reproduce_p0.sh
```

This re-evaluates saved suites without model calls. Compare `experiments/p0/evaluation_repro/` with [the archived results](experiments/p0/evaluation/). The team reproduced the reported summaries on Windows and Linux. Generating new suites can yield different outputs.

For the original pilot, run the following in a separate isolated copy with dependencies installed.

```bash
bash reproduce.sh
```

The script rewrites `experiments/extraction/` and `experiments/evaluation/` in place. Afterwards `git status` should list at most the extraction timings and the figure files (PNG/PDF), which depend on the machine and the matplotlib version.

Keep the historical pilot labels. For a strict-hit audit use the `strict_hit` column of `experiments/evaluation/run*/drift_per_test.csv`; the `verdict` column keeps the historical labels, which count four error-to-pass transitions as hits. The two studies have different prompts, suite sizes and inputs.

## Dataset (Section IV.A)

The authors constructed 15 Python pairs from HMS Business Rules v1.2. The decision log records earlier behavior for P05, P10 and P14. Related entries for P11 and P15 omit the earlier formula. The remaining ten Before behaviors were constructed for this study. No pair is a mined commit. The 45 probes compare observed outputs, with 22 differences and at least one difference in every pair. See Table III for the edit categories.

## Pilot results

**ΔAST extraction (Table IV).** The extractor located the changed function in all 15 pairs and reported 22 edits. Twelve pairs required a single edit. The extractor omitted all cosmetic changes. A line diff included 11 cosmetic lines among 58 changed nonblank lines (19.0%).

**Regression effectiveness (Table V).** Each suite is run on both versions and receives exactly one outcome (mean of 3 runs, N = 15 suites per run):

| Method | DETECT | NEUTRAL | BROKEN | OTHER |
|---|---|---|---|---|
| Baseline | 64.4% | 4.4% | 28.9% | 2.2% |
| ΔAST v1 | 82.2% | 2.2% | 15.6% | 0.0% |
| ΔAST v2 | 82.2% | 4.4% | 13.3% | 0.0% |

Post hoc, the baseline reached any-hit in 41 of 45 slots (41 of 44 observable), v1 in 42/45 and v2 in 38/45. BROKEN with hit was 12/13, 5/7 and 1/6.

The exact McNemar test of DETECT against not DETECT, paired by pair (Table VI), is not significant in any run (p ≥ 0.125). The pilot cannot isolate an effect of ΔAST.

**Test smells (Table VII).** Mean flags per test function were 1.10 for the baseline, 0.06 for ΔAST v1 and 0.00 for ΔAST v2. The detector checks 11 smell types. Only Assertion Roulette, Magic Number Test, and Conditional Test Logic occurred; Eager Test and the other seven had zero instances.

## Notes for interpretation

- **Pilot suites.** Produced by TV4 with `gemini-3.5-flash-lite` (temperature 0.0) on 28 November 2026 in three repeated runs, 135 suites in total. TV4's own labels (`tv4_pipeline/results/`) agree with TV3's DETECT/NEUTRAL/BROKEN/OTHER classification on all 135 suites. Before evaluation, TV3 verified that none of the files matches the offline mock fixtures of the generator, that v1 and v2 differ, and that the runs differ. One suite (`run3/baseline/P12`) contains a syntax error produced by the model. It is kept unchanged and classified as OTHER.
- **Failure diagnosis.** P03 contained discriminating tests in three BROKEN baseline suites. P06 and P10 illustrate argument-contract issues. These examples do not identify a single cause.
- **Confounding.** The baseline received After only. Inputs, stage count, prompt rules and suite size varied together. The v2 prompt restricted numeric literals in assertions. Flags measure specific detector patterns.
- **Generalization.** These 15 development pairs were reused for tuning and repeated runs. No independent business oracle, held-out benchmark or multi-language evidence is claimed.

## Contributors

| Member | Role | Content in this repo |
|---|---|---|
| TV1 – Vy | Literature and qualitative review | Source notes (`docs/p0/references.md`), failure rubric, review of the 62 non-DETECT P0 suites |
| TV2 – An Thùy | Study protocol and paper | Protocol, freeze and approval record, review response (`docs/p0/`) |
| TV3 – Võ Thành Đạt | AST-Diff & Dataset Engineer | `tv3_astdiff/` (dataset, ΔAST extractor, pilot and P0 evaluators, smell detector), `experiments/extraction/`, `experiments/evaluation/`, `experiments/p0/extraction/`, `experiments/p0/evaluation/`, `reproduce*.sh` |
| TV4 – Diễn | LLM Pipeline & Test Smell Engineer | `tv4_pipeline/` (pilot and P0 generation, prompts, request summaries), `experiments/generated_tests/` (135 pilot suites), `experiments/p0/generated_tests/`, `rationales/`, `logs/`, `requests.jsonl` |

## Repository layout

```
.
├── reproduce.sh                  # one command: regenerate every TV3 number, table and figure (pilot)
├── reproduce_p0.sh               # P0 (A–G): re-evaluate the saved suites, no API call
├── requirements.txt              # pytest, matplotlib (no network or API key needed to reproduce)
├── docs/p0/                      # protocol, freeze record, evaluation environment, Dockerfile.eval, rubric, provenance, sources
├── tv3_astdiff/
│   ├── dataset/
│   │   ├── build_dataset.py      # generates the 15 Before/After pairs
│   │   └── pairs/P01…P15/        # before.py, after.py, meta.json (BR id, change category, entry, probes)
│   ├── src/
│   │   ├── delta_ast.py          # Syntax-Guided Change Slicing (Section III.A)
│   │   ├── validate_dataset.py   # every pair must show an observable behavior change (Section IV.A)
│   │   ├── run_extraction.py     # batch ΔAST + line-diff comparison (Table IV) + LLM inputs
│   │   ├── drift_eval.py         # differential Before/After execution → DETECT/NEUTRAL/BROKEN/OTHER (Section IV.B)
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
│   ├── run_pipeline.py, run_all.ps1   # pilot generation
│   ├── run_p0.py, summarize_requests.py   # P0 generation (arms A–G) and request-log summary
│   ├── requirements.txt          # generation only (google-genai); not needed for scoring
│   ├── src/                      # llm_client, baseline, pipeline_2stage (ΔAST v1/v2), p0_arms, runner, metrics
│   ├── src/prompts/              # pilot templates; src/prompts/p0/ for P0
│   ├── tests/                    # generator tests (offline)
│   ├── outputs_run{1,2,3}/       # raw pilot responses and Stage 1 rationales
│   └── results/                  # TV4's metrics for pilot runs 1–3 (CSV + JSON)
├── tools/java-extractor/         # separate Java localization checks
└── experiments/
    ├── p1/                       # held-out Python study and replay scripts
    ├── extraction/               # ΔAST slices (txt + json), extraction_summary.csv, llm_inputs.jsonl, observed probe outputs
    ├── generated_tests/run{1,2,3}/{baseline,delta_ast,delta_ast_v2}/P01…P15/test_*.py
    ├── p0/                       # plan.jsonl, run_config.json, requests.jsonl, extraction/, generated_tests/, rationales/, logs/, evaluation/
    └── evaluation/
        ├── run{1,2,3}/           # drift_summary.json, drift_per_test.csv, smells_summary.json
        ├── tables_runs.md        # pilot outcome, smell and McNemar tables
        ├── per_pair_outcomes.csv # outcome of every pair, run, and method
        ├── fig_outcomes_runs.*   # archived pilot outcomes
        ├── fig_smells_runs.*     # archived smell plot
        └── diagnosis_non_detect.txt  # why each non-DETECT suite failed (one line per case)
```

## References

- J.-R. Falleri et al., "Fine-grained and accurate source code differencing," ASE 2014. (GumTree)
- B. Fluri et al., "Change distilling: Tree differencing for fine-grained source code change extraction," IEEE TSE, 2007. (ChangeDistiller)
- A. Peruma et al., "tsDetect: An open source test smells detection tool," ESEC/FSE 2020.
- T. Wang et al., "PyNose: A test smell detector for Python," ASE 2021.
