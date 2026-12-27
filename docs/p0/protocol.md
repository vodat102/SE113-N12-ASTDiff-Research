# Team 12 — P0 controlled comparison, r2

Revision for approval, 27 December 2026. A01 and A02 are prospective. The 135 historical pilot suites remain separate. The two Vietnamese passages in §§5–6 reproduce the operative r2 amendments. The dated [freeze record](freeze.md) controls execution.

## 1. Questions and scope

The paper asks how often each complete configuration produces a valid discriminating suite (RQ1), how sizes and detector flags differ (RQ2), and which failing suites still contain a discriminating test (post hoc RQ3). P0 asks whether ΔAST adds information when both code versions are available and which differences persist under common instructions. RQ1 motivates B, C and D. RQ2 motivates F−G. Review failures across arms for RQ3.

The primary estimand is the difference in DETECT rates in percentage points between D and B, averaging over 15 pairs and three runs of those same pairs. The two-sided null for the matched comparison is equal probabilities of D-only and B-only detections. Report effects in either direction. Report D−B, B−A, C−B, D−C, E−D, F−E, F−B and F−G. Only the first is primary. RQ3 was identified after inspecting the original pilot.

## 2. Treatments

| Arm | Context at test generation | Style rules | Interpretation |
|---|---|---|---|
| A | After | On | Standardized reference, generated anew |
| B | Before and After | On | B−A measures availability of the earlier version |
| C | B plus unified diff, 3 context lines | On | C−B measures added textual diff |
| D | B plus ΔAST | On | D−B primary. D−C compares representations |
| E | D plus shared rationale | On | E−D adds rationale, context length and a generation stage |
| F | Rationale, After signatures and docstrings | On | F−E removes both bodies and diff at test generation |
| G | Same as F | Off | F−G compares the explicit style instruction block |

For E/F/G, generate a single rationale per pair and run from D's inputs. Generate it before the first of those three arms, reuse the exact content and record its hash. Ask for inferred intent, behavior contrast, boundaries and invariants without copied implementations. Record any leakage or missing required output. The F−B contrast compares complete workflows. F−E does not identify the isolated effect of hiding the After body.

Omit the conditional instruction starting “If a change is described” in every arm. Exclude the pair identifier from the rendered change slice. Use the same entry name, base instructions, output format, import, generation controls and error policy for all arms. Keep the same general goal of testing a boundary and a stable case. Only the style block varies between F/G. No probes, expected outputs, SRS, evaluator feedback, test responses from other arms, or pilot tests may enter the prompts. Preserve original source comments and docstrings. Rule IDs remain inside After in P02, P06, P08 and P14 and are repeated in C’s diff. B and D see the same source. Interpret D−C and F−E in light of this difference. Record the full rendered prompts and actual lengths. The optional rationale step incurs additional cost. Log shared costs separately.

## 3. Sampling and schedule

Use the same 15 constructed HMS pairs. They were seen during prompt development. The deterministic schedule uses seed 1203. Run three blocks, shuffling pairs and then arms within each pair. Use fresh contexts for each test generation. There are 315 planned slots plus 45 shared rationales, or 360 logical calls before retries if all succeed. These are planned counts. Each suite that can be executed runs against both versions in isolation, including suites that fail on After.

## 4. Generation and execution

Request exactly three pytest cases after parameter expansion. Preserve prompts, successful responses, generated code and available error metadata. Keep credentials and sensitive logs out of public artifacts. Do not regenerate malformed or poorly performing tests. Do not edit generated assertions. If interrupted, resume missing slots using immutable IDs and verified hashes. Keep dry runs separate. Record transport retries and each request, including failures. If a shared rationale is unavailable after retries, mark the three dependent slots and record their common cause.

## 5. Budget and stopping rules

> Phản hồi bị cắt vì hết giới hạn token, bị chặn, không có khối code, hoặc vẫn rỗng sau 4 lần thử là kết quả cuối. Không sinh lại các vị trí này, tính là OTHER với lý do generation_error. Mức suy luận (thinking level) của model khóa ở `minimal`.

Use explicit model selection and no fallback. The proposed ID is `gemini-3.5-flash-lite`. Temperature 0.0, thinking level `minimal`, 2,048 output tokens per stage, 60 s per request, one SDK attempt. Up to four application attempts with delays of 5, 15 and 30 s on transient errors, short-term rate limits and empty output. Stop on a daily quota limit, exhausted 429 retries, configuration errors or three consecutive transient slot failures. Resume operational interruptions only with the same recorded configuration. Never resample terminal response failures. The fenced Python code requirement applies to Stage 2. An unusable shared rationale prevents all three dependent generations. Report their common cause.

Record actual requests and retries per stage, charge the shared stage once, and report input, candidate and thinking tokens separately. Record missing usage. Report the price tier and date. Run evaluation without credentials or network access, 60 s per version, using [evaluation_env.md](evaluation_env.md).

## 6. Outcome rules

> Một hit cần cùng một test fail một check ở Before và pass ở After. Check fail gồm AssertionError và `pytest.raises` không được thỏa, tức mã chạy xong nhưng không ném ngoại lệ mong đợi. Mọi ngoại lệ khác ở Before là runtime error. Runtime error → pass được ghi riêng, không tính là hit.

P14 illustrates the rule. Before can return normally when the test expects an exception. The check fails, while After raises the expected exception. A wrong exception is a runtime error. Preserve pilot labels, including the original treatment of exception checks.


Match by pair, run, arm and pytest nodeid, including parameter values. A hit requires a failed check on Before (assertion or unmet pytest.raises) and a pass on After for the same nodeid. Do not use the legacy verdict column to infer this. Log error → pass and pass → assertion failure separately.

Apply the first applicable suite rule.

1. Missing generation, collection failure, empty suite, timeout, invalid report or unmatched node sets → OTHER with a specific reason. Never count a missing observation as evidence of a miss at test level.
2. Any ordinary test failure or runtime error on After → BROKEN, even if another test discriminates.
3. If all tests pass on After and at least one discriminates → DETECT.
4. If all pass on both versions → NEUTRAL.
5. Otherwise → OTHER. Explicit skips and expected failures are not passes.

The primary denominator is 15 scheduled slots per arm and run. Count API failures separately within OTHER and also report generated-only sensitivity results. Do not silently drop missing slots. Produce a sensitivity analysis on matched pairs where both arms generated exactly three collected cases. It is a selected subset, not the primary estimate. Report counts of functions and collected cases separately.

For each observable suite report any_hit. For unobservable cases use NA. Report both observed-hit yield per planned slot and the fraction among evaluable suites. Report BROKEN with a hit divided by evaluable BROKEN, plus missing counts. For zero denominators report NA. Never add overlapping indicators to the four mutually exclusive outcomes.

Compute SD as the number of flagged (function, smell type) pairs divided by analyzed functions, STR as flagged functions divided by analyzed functions. The summary uses all 11 categories for SD and STR. Report parse failures and analyzed counts. Summarize four targeted types in the paper. A parse failure does not imply zero smells.

## 7. Analysis

For each run tabulate DETECT counts, B-only and D-only outcomes by pair. With b = D-only and c = B-only, the effect is 100 × (b−c)/15. Report exact two-sided McNemar p-values per run and Holm-adjusted values for the three primary per-run tests at family level 0.05. When b+c = 0 report p = 1. Do not pool the runs as 45 independent pairs.

Average each pair's three DETECT differences, then average the 15 pair values. Estimate a descriptive 95% percentile interval by resampling the 15 pair IDs with replacement 10,000 times, keeping all runs and arms for each sampled ID together, seed 1203. State that small, selected development data limit this interval. Report each secondary contrast by run. Compare any_hit only on jointly observable pairs. Derive generated-only and size-matched sensitivity checks separately from per_suite.csv. Report SD differences in density units and STR differences in percentage points.

Follow [the rubric](failure_rubric.md) for review. Default to all non-DETECT suites. If capacity requires sampling, set the sampling decision before inspecting P0 outcomes. For each nonempty arm × non-DETECT outcome stratum sample min(3, available) using seed 1205 on sorted slot IDs. Also include every non-DETECT instance of P03, P06, P10, P11 and P15. Deduplicate by slot. Disclose denominators and avoid population estimates from the enriched sample. Two reviewers code independently and report exact agreement of the cause sets by suite before adjudication. An adjudicates unresolved cases, leaving uncertain causes unknown. Independent validation of all business oracles remains future work.

## 8. Reporting

Report the complete schedule, missing slots, model and prompt versions, raw counts by run, the primary contrast with uncertainty, actual suite sizes, costs, errors and exclusions. Preserve the pilot/P0 separation. Any change after freeze creates a dated deviation record. The study does not aim to reach a predetermined significance level by collecting more runs.
