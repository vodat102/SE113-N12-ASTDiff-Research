"""Aggregate P0 results (configurations A-G) into the tables of Section V.A.

Input : per_suite.csv written by p0_eval.py (one row per plan slot).
Output (same folder):
  summary.csv     run, arm, n_planned, n_generated, detect, broken, neutral, other,
                  n_observed, hit_suites, broken_with_hit, n_size_ok, sd, str   (run = 1..3 and "all")
  contrasts.csv   run, arm_x, arm_y, metric, n_pairs, b, c, delta_pp, p_exact, p_holm
                  metric DETECT and any_hit: b = pairs where only arm_x succeeds, c = only arm_y,
                  delta_pp = 100 (b - c) / n_pairs, exact two-sided McNemar per run.
                  any_hit uses only pairs observed in both arms (n_pairs says how many).
                  metric SD: delta = SD_x - SD_y (not percentage points); b, c, p left empty.
                  p_holm: Holm correction across the three runs of the primary contrast D-B (DETECT).
  primary_d_minus_b.json  D - B on DETECT: per-pair mean over the 3 runs, cluster bootstrap over
                  the 15 pairs (runs of a pair stay together), 10,000 resamples, fixed seed, 95% CI.
  tables_p0.md    the same numbers as Markdown tables.
Rates over 15 planned slots per run and arm count a failed generation as OTHER (generation_error).

Usage: python3 src/aggregate_p0.py ../experiments/p0/evaluation [--seed 1203] [--boot 10000]
"""
import argparse
import csv
import json
import os
import random
import statistics as st
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aggregate_runs import mcnemar  # noqa: E402

ARMS = "ABCDEFG"
# (arm_x, arm_y): primary contrast first, then the exploratory ones of the protocol
CONTRASTS = [("D", "B"), ("B", "A"), ("C", "B"), ("D", "C"), ("E", "D"), ("F", "E"), ("F", "B"), ("F", "G")]


def num(v):
    return None if v in ("", "NA", None) else float(v)


def summary_rows(rows, runs):
    out = []
    for run in [*runs, "all"]:
        for arm in ARMS:
            blk = [r for r in rows if r["arm"] == arm and (run == "all" or r["run"] == run)]
            if not blk:
                continue
            fun = [num(r["n_functions"]) for r in blk if r["parse_ok"] == "1"]
            sm = [num(r["smell_count"]) for r in blk if r["parse_ok"] == "1"]
            smelly = [num(r["smelly_functions"]) for r in blk if r["parse_ok"] == "1"]
            nf = sum(fun)
            obs = [r for r in blk if r["any_hit"] in ("0", "1")]
            out.append(dict(
                run=run, arm=arm, n_planned=len(blk),
                n_generated=sum(r["generation_status"] == "ok" for r in blk),
                detect=sum(r["outcome"] == "DETECT" for r in blk),
                broken=sum(r["outcome"] == "BROKEN" for r in blk),
                neutral=sum(r["outcome"] == "NEUTRAL" for r in blk),
                other=sum(r["outcome"] == "OTHER" for r in blk),
                n_observed=len(obs), hit_suites=sum(r["any_hit"] == "1" for r in obs),
                broken_with_hit=sum(r["outcome"] == "BROKEN" and r["any_hit"] == "1" for r in blk),
                n_size_ok=sum(r["size_ok"] == "1" for r in blk),
                sd=round(sum(sm) / nf, 3) if nf else "NA",
                str=round(sum(smelly) / nf, 3) if nf else "NA"))
    return out


def paired(rows, run, x, y, metric):
    by = {(r["pair"], r["arm"]): r for r in rows if r["run"] == run}
    pairs = sorted({p for p, _ in by})
    b = c = n = 0
    for p in pairs:
        rx, ry = by.get((p, x)), by.get((p, y))
        if not rx or not ry:
            continue
        if metric == "DETECT":
            sx, sy = rx["outcome"] == "DETECT", ry["outcome"] == "DETECT"
        else:
            if rx["any_hit"] not in ("0", "1") or ry["any_hit"] not in ("0", "1"):
                continue
            sx, sy = rx["any_hit"] == "1", ry["any_hit"] == "1"
        n += 1
        b += sx and not sy
        c += sy and not sx
    return n, b, c


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, running = [0.0] * len(ps), 0.0
    for k, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - k) * ps[i]))
        adj[i] = running
    return adj


def contrast_rows(rows, summ, runs):
    out = []
    for x, y in CONTRASTS:
        for metric in ("DETECT", "any_hit"):
            for run in runs:
                n, b, c = paired(rows, run, x, y, metric)
                if n == 0:
                    continue
                out.append(dict(run=run, arm_x=x, arm_y=y, metric=metric, n_pairs=n, b=b, c=c,
                                delta_pp=round(100 * (b - c) / n, 1), p_exact=round(mcnemar(b, c), 4),
                                p_holm=""))
        sd = {(s["run"], s["arm"]): s["sd"] for s in summ}
        for run in runs:
            if isinstance(sd.get((run, x)), float) and isinstance(sd.get((run, y)), float):
                out.append(dict(run=run, arm_x=x, arm_y=y, metric="SD", n_pairs="", b="", c="",
                                delta_pp=round(sd[(run, x)] - sd[(run, y)], 3), p_exact="", p_holm=""))
    prim = [r for r in out if (r["arm_x"], r["arm_y"], r["metric"]) == ("D", "B", "DETECT")]
    for r, p in zip(prim, holm([r["p_exact"] for r in prim])):
        r["p_holm"] = round(p, 4)
    return out


def bootstrap_d_minus_b(rows, runs, seed, n_boot):
    by = {(r["run"], r["pair"], r["arm"]): r["outcome"] == "DETECT" for r in rows}
    pairs = sorted({r["pair"] for r in rows})
    diffs = []
    for p in pairs:
        ds = [int(by[(run, p, "D")]) - int(by[(run, p, "B")]) for run in runs
              if (run, p, "D") in by and (run, p, "B") in by]
        if ds:
            diffs.append(st.mean(ds))
    if not diffs:
        return None
    rng = random.Random(seed)
    boots = sorted(st.mean(rng.choice(diffs) for _ in diffs) for _ in range(n_boot))
    lo, hi = boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot) - 1]
    return dict(contrast="D - B", metric="DETECT", n_pairs=len(diffs), runs=len(runs),
                mean_delta_pp=round(100 * st.mean(diffs), 1),
                ci95_pp=[round(100 * lo, 1), round(100 * hi, 1)],
                bootstrap="cluster by pair, runs kept together", resamples=n_boot, seed=seed)


def markdown(summ, contr, prim):
    L = ["# P0 results (generated by aggregate_p0.py)", "",
         "## Outcomes per run and configuration (15 planned slots each)", "",
         "| Run | Arm | Generated | DETECT | BROKEN | NEUTRAL | OTHER | any_hit / observed | BROKEN with hit | size ok | SD | STR |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in summ:
        L.append(f"| {s['run']} | {s['arm']} | {s['n_generated']}/{s['n_planned']} | {s['detect']} | {s['broken']} | "
                 f"{s['neutral']} | {s['other']} | {s['hit_suites']}/{s['n_observed']} | {s['broken_with_hit']} | "
                 f"{s['n_size_ok']} | {s['sd']} | {s['str']} |")
    L += ["", "## Paired contrasts (exact two-sided McNemar per run)", "",
          "| Run | Contrast | Metric | n | b | c | Δ | p | p (Holm, D−B) |", "|---|---|---|---|---|---|---|---|---|"]
    for c in contr:
        L.append(f"| {c['run']} | {c['arm_x']} − {c['arm_y']} | {c['metric']} | {c['n_pairs']} | {c['b']} | {c['c']} | "
                 f"{c['delta_pp']} | {c['p_exact']} | {c['p_holm']} |")
    if prim:
        L += ["", f"Primary contrast D − B (DETECT): mean {prim['mean_delta_pp']} pp over {prim['n_pairs']} pairs, "
              f"95% CI {prim['ci95_pp']} (cluster bootstrap, {prim['resamples']} resamples, seed {prim['seed']})."]
    L += ["", "Δ is in percentage points for DETECT and any_hit, and a difference in smells per test function for SD.",
          "Comparisons other than D − B are exploratory. The 15 pairs are the development set of the prompts."]
    return "\n".join(L) + "\n"


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("eval_dir")
    ap.add_argument("--seed", type=int, default=1203)
    ap.add_argument("--boot", type=int, default=10000)
    a = ap.parse_args()
    rows = list(csv.DictReader(open(os.path.join(a.eval_dir, "per_suite.csv"), encoding="utf-8")))
    runs = sorted({r["run"] for r in rows})
    summ = summary_rows(rows, runs)
    contr = contrast_rows(rows, summ, runs)
    prim = bootstrap_d_minus_b(rows, runs, a.seed, a.boot)
    write_csv(os.path.join(a.eval_dir, "summary.csv"), summ)
    write_csv(os.path.join(a.eval_dir, "contrasts.csv"), contr)
    with open(os.path.join(a.eval_dir, "primary_d_minus_b.json"), "w", encoding="utf-8") as f:
        json.dump(prim, f, indent=2)
    with open(os.path.join(a.eval_dir, "tables_p0.md"), "w", encoding="utf-8") as f:
        f.write(markdown(summ, contr, prim))
    for s in summ:
        if s["run"] == "all":
            print(f"{s['arm']}: DETECT {s['detect']}/{s['n_planned']}  BROKEN {s['broken']}  any_hit "
                  f"{s['hit_suites']}/{s['n_observed']}  SD {s['sd']}")
    if prim:
        print(f"D - B: {prim['mean_delta_pp']} pp, 95% CI {prim['ci95_pp']}")


if __name__ == "__main__":
    main()
