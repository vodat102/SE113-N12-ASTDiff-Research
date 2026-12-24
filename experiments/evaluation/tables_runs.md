### TABLE IV (Section V.A.2) — Outcome per pair, mean over 3 runs [min–max], N = 15 pairs per run

| Method | DETECT (RCR) | NEUTRAL (SDR) | BROKEN (BR) | OTHER (OR) |
|---|---|---|---|---|
| Baseline | 9.7 (64.4%) [8–12] | 0.7 (4.4%) [0–1] | 4.3 (28.9%) [1–6] | 0.3 (2.2%) [0–1] |
| ΔAST v1 | 12.3 (82.2%) [12–13] | 0.3 (2.2%) [0–1] | 2.3 (15.6%) [2–3] | 0.0 (0.0%) [0–0] |
| ΔAST v2 | 12.3 (82.2%) [11–13] | 0.7 (4.4%) [0–1] | 2.0 (13.3%) [1–3] | 0.0 (0.0%) [0–0] |

Per run (DETECT / NEUTRAL / BROKEN / OTHER):

- Run 1: Baseline 9/0/6/0; ΔAST v1 12/0/3/0; ΔAST v2 13/0/2/0
- Run 2: Baseline 8/1/6/0; ΔAST v1 13/0/2/0; ΔAST v2 11/1/3/0
- Run 3: Baseline 12/1/1/1; ΔAST v1 12/1/2/0; ΔAST v2 13/1/1/0

Exact McNemar test per run, DETECT vs. not DETECT, paired by pair id (vs Baseline):

- ΔAST v1: run 1: b=4, c=1, p=0.375; run 2: b=6, c=1, p=0.125; run 3: b=3, c=3, p=1.000
- ΔAST v2: run 1: b=5, c=1, p=0.219; run 2: b=5, c=2, p=0.453; run 3: b=3, c=2, p=1.000

Pooled over runs (pair-runs = 45; descriptive, runs are not independent samples):

- Baseline: DETECT 29/45, NEUTRAL 2/45, BROKEN 13/45, OTHER 1/45
- ΔAST v1: DETECT 37/45, NEUTRAL 1/45, BROKEN 7/45, OTHER 0/45
- ΔAST v2: DETECT 37/45, NEUTRAL 2/45, BROKEN 6/45, OTHER 0/45

### TABLE V (Section V.A.3) — Test smells, mean over 3 runs [min–max]

| Method | Test functions | SD (instances / function) | STR (smelly / functions) | AssertionRoulette | MagicNumberTest | EagerTest | ConditionalTestLogic |
|---|---|---|---|---|---|---|---|
| Baseline | 102.3 [94–109] | 1.10 [1.03–1.14] | 79.6% [75.5–83.5] | 37.7 | 73.0 | 0.0 | 1.3 |
| ΔAST v1 | 45.7 [45–46] | 0.06 [0.02–0.09] | 5.8% [2.2–8.7] | 0.0 | 2.3 | 0.0 | 0.3 |
| ΔAST v2 | 30.7 [30–32] | 0.00 [0.00–0.00] | 0.0% [0.0–0.0] | 0.0 | 0.0 | 0.0 | 0.0 |
