# Pilot audit and table crosswalk

Source files are `experiments/evaluation/run{1,2,3}/drift_per_test.csv`. There are 729 rows including one collection marker for baseline P12, run 3. Group by run, method and pair. Treat the collection marker as unobservable, including for any-hit. For a strict pilot hit, require Before = fail and After = pass on the same test. The historical verdict column is unsuitable for this audit.

| Method | DETECT by run | NEUTRAL | BROKEN | OTHER | Any-hit by run | Hits / observable suites | BROKEN with hit |
|---|---|---:|---:|---:|---|---:|---:|
| Baseline | 9, 8, 12 | 2 | 13 | 1 | 14, 14, 13 | 41/44 | 12/13 |
| ΔAST v1 | 12, 13, 12 | 1 | 7 | 0 | 15, 13, 14 | 42/45 | 5/7 |
| ΔAST v2 | 13, 11, 13 | 2 | 6 | 0 | 13, 12, 13 | 38/45 | 1/6 |

Each method has 45 scheduled suites. Baseline any-hit yield per planned suite is 41/45. The observed fraction is 41/44. The unobservable case is not evidence of a test-level miss. Four runtime-error-to-pass rows (P14 baseline, all runs, P10 v2 run 1) are excluded. One pass-to-fail row occurs in P11 v2 run 2. P03 baseline has 7/28, 3/7 and 10/31 strict hits. Exactly one case failed or errored on After in each run.

| Comparison | Run 1 (b,c,p) | Run 2 (b,c,p) | Run 3 (b,c,p) |
|---|---|---|---|
| v1 vs baseline | 4,1,0.375 | 6,1,0.125 | 3,3,1.000 |
| v2 vs baseline | 5,1,0.219 | 5,2,0.453 | 3,2,1.000 |

Here b means variant-only DETECT and c means baseline-only DETECT. The exact two-sided test doubles the smaller binomial tail with probability 0.5, capped at one. Do not pool independent units across runs. The r2 exception-check change applies only to the future P0 evaluation.

The three previously unnumbered tables become I–III. Extraction, outcomes, paired tests and smells move from I–IV in the incoming Word draft to IV–VII. Older scripts use other numbering. Match on content. Keep historic results intact.
