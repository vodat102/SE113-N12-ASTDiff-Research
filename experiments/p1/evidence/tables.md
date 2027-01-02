# P1 results on 19 held-out Python changes

Each model has 399 scheduled slots, including failures. Each arm has 57 slots from 19 projects and three runs. DETECT requires every case to pass on After and at least one matched assertion to fail on Before. Hit counts include discriminating checks in BROKEN suites. Both measures concern observed behavior. Neither establishes correctness against a specification.

## Outcomes

All arms see both versions. A, B and C write tests directly with code alone, an additional textual diff or an additional AST slice, respectively. D, E and F use the corresponding inputs to predict behavior before writing tests. G drafts and reviews tests with both versions.

| Model | Arm | Slots | DETECT | DETECT % | BROKEN | NEUTRAL | OTHER | Hit |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Gemini 3.5 Flash-Lite | A | 57 | 23 | 40.4 | 10 | 23 | 1 | 24 |
| Gemini 3.5 Flash-Lite | B | 57 | 35 | 61.4 | 8 | 14 | 0 | 36 |
| Gemini 3.5 Flash-Lite | C | 57 | 29 | 50.9 | 11 | 14 | 3 | 30 |
| Gemini 3.5 Flash-Lite | D | 57 | 32 | 56.1 | 16 | 9 | 0 | 36 |
| Gemini 3.5 Flash-Lite | E | 57 | 40 | 70.2 | 12 | 5 | 0 | 42 |
| Gemini 3.5 Flash-Lite | F | 57 | 35 | 61.4 | 15 | 6 | 1 | 41 |
| Gemini 3.5 Flash-Lite | G | 57 | 22 | 38.6 | 14 | 19 | 2 | 24 |
| Gemini 3.5 Flash-Lite | ALL | 399 | 216 | 54.1 | 86 | 90 | 7 | 233 |
| GPT-OSS 120B | A | 57 | 19 | 33.3 | 22 | 12 | 4 | 24 |
| GPT-OSS 120B | B | 57 | 29 | 50.9 | 14 | 12 | 2 | 32 |
| GPT-OSS 120B | C | 57 | 34 | 59.6 | 12 | 8 | 3 | 37 |
| GPT-OSS 120B | D | 57 | 30 | 52.6 | 16 | 3 | 8 | 39 |
| GPT-OSS 120B | E | 57 | 27 | 47.4 | 19 | 5 | 6 | 34 |
| GPT-OSS 120B | F | 57 | 38 | 66.7 | 15 | 1 | 3 | 45 |
| GPT-OSS 120B | G | 57 | 21 | 36.8 | 20 | 11 | 5 | 27 |
| GPT-OSS 120B | ALL | 399 | 198 | 49.6 | 118 | 52 | 31 | 238 |

The ledger contains 1,249 API attempts and five local input guards. There were 786 generated suites. The 12 missing suites remain in OTHER. Four responses were lost, three rationales reached the length limit and five H25 prompts exceeded the local input bound. Other reasons for OTHER include collection problems, unmatched identifiers and differences involving only runtime errors. Two offline executions agreed byte for byte across all 11 scoring files.

## Predicting behavior versus drafting and reviewing

The prespecified exploratory comparison D minus G on Gemini yielded +17.54 percentage points. The primary 95% project-clustered t interval was [−2.04, +37.12], with 18 degrees of freedom and a two-sided p of .0761. The evidence is inconclusive at .05. GPT-OSS showed a descriptive difference of +15.79 points. The two arms have the same planned call ceiling. Actual token use differs.

| Model | Run | Both detect | D only | G only | Neither |
|---|---|---:|---:|---:|---:|
| Gemini 3.5 Flash-Lite | 1 | 7 | 3 | 1 | 8 |
| Gemini 3.5 Flash-Lite | 2 | 5 | 5 | 2 | 7 |
| Gemini 3.5 Flash-Lite | 3 | 5 | 7 | 2 | 5 |
| Gemini 3.5 Flash-Lite | ALL | 17 | 15 | 5 | 20 |
| GPT-OSS 120B | 1 | 5 | 4 | 5 | 5 |
| GPT-OSS 120B | 2 | 4 | 6 | 2 | 7 |
| GPT-OSS 120B | 3 | 3 | 8 | 2 | 6 |
| GPT-OSS 120B | ALL | 12 | 18 | 9 | 18 |

## Supplementary contrasts

Entries show percentage-point differences and 95% percentile bootstrap intervals from 10,000 draws with seed 1203. Each project contributes one change and retains all its runs. The primary t interval above governs the principal comparison.

| Contrast | Gemini | GPT-OSS |
|---|---:|---:|
| D-G | +17.5 [0.0, 35.1] | +15.8 [-1.8, 35.1] |
| C-A | +10.5 [0.0, 24.6] | +26.3 [5.3, 47.4] |
| C-B | -10.5 [-24.6, 1.8] | +8.8 [-8.8, 26.3] |
| F-D | +5.3 [-8.8, 19.3] | +14.0 [-1.8, 29.8] |
| F-E | -8.8 [-24.6, 8.8] | +19.3 [5.3, 33.3] |
| D-A | +15.8 [-1.8, 33.3] | +19.3 [-3.5, 42.1] |
| E-B | +8.8 [-1.8, 21.1] | -3.5 [-22.8, 15.8] |
| F-C | +10.5 [-8.8, 28.1] | +7.0 [-5.3, 21.1] |
| B-A | +21.1 [8.8, 35.1] | +17.5 [3.5, 31.6] |
| E-D | +14.0 [0.0, 29.8] | -5.3 [-22.8, 10.5] |
| (F-D)-(C-A) | -5.3 [-22.8, 12.3] | -12.3 [-38.6, 12.3] |
| (F-E)-(C-B) | +1.8 [-15.8, 21.1] | +10.5 [-10.5, 29.8] |

The AST slice yielded more detections than the two versions alone in both direct conditions. Relative to a textual diff, the observed advantage changed direction between models. The highest observed counts were E on Gemini and F on GPT-OSS. These rankings do not establish a generally superior representation.

## RQ3. Do assertions repeat a conflicting prediction?

| Model | Repeated / linked conflicts | Reached checks only | Suites with repetition / suites with a linked conflict |
|---|---:|---:|---:|
| Gemini 3.5 Flash-Lite | 26/31 (83.9%) | 19/24 (79.2%) | 19/22 |
| GPT-OSS 120B | 34/39 (87.2%) | 27/32 (84.4%) | 27/31 |

The two sets of predictions were selected for traceability. Their rates do not measure model-wide error prevalence or a difference in model quality. Seven expectations per model appeared only in source because an exception occurred before the check. All seven per model repeated the conflicting prediction.

The author confirmed the additional H16 link separately after the original 115 decisions. The H16 input was a UUID object, outside the documented string type. Omitting this one link leaves GPT-OSS at 33/38 (86.8%) overall and 26/31 (83.9%) for reached checks. We retain both analyses to show the effect of this decision.

For H30 both models repeated a conflicting prediction on different inputs. In H21 Gemini correctly predicted the suffix of 111 but wrote an assertion for the old suffix. See [methods and counting rules](../docs/RQ3.md).

## Supplementary check of the two-call control

For each project and run, keep the block only when D and G each produced a suite, made one API attempt for each of two stages and had complete usage. Counts are descriptive. The original analysis keeps all 57 blocks per model.

| Model | Blocks | D DETECT | G DETECT | D only | G only | D tokens | G tokens |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gemini | 57 | 32 | 22 | 15 | 5 | 220,517 | 226,368 |
| GPT-OSS | 51 | 29 | 20 | 17 | 8 | 254,767 | 199,963 |

Both subsets cover 19 projects. The GPT-OSS subset drops six blocks and uses 27.4% more reported tokens in D than G. Conditioning on observed completion can change the mix of cases. This check cannot identify a rationale effect at a fixed token budget. See [the evidence map](../docs/TRACEABILITY.md).
