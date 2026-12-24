"""Build the V.A.2 / V.A.3 tables (IV.C metrics) and exact McNemar tests.

Reads outputs/eval/drift_summary.json and smells_summary.json (from drift_eval.py
and run_smells.py) and writes outputs/eval/tables_VA.md.

V.A.2: per method, pairs in DETECT / NEUTRAL / BROKEN / OTHER as "k/15 (x%)".
       RCR = DETECT/N, SDR = NEUTRAL/N, BR = BROKEN/N, OR = OTHER/N (sum = 100%).
V.A.3: per method, number of test functions, Smell Density (instances / test
       functions), Smelly Test Ratio (test functions with >= 1 smell / test functions),
       and counts per smell type.
McNemar (exact, two-sided) on DETECT vs not-DETECT, each pipeline vs baseline,
paired by pair id: p = min(1, 2 * P[Binom(b + c, 0.5) <= min(b, c)]).

Usage: python3 src/report_tables.py [outputs/eval] [--baseline baseline]
"""
import argparse
import json
import math
import os

COLS = ["AssertionRoulette", "MagicNumberTest", "EagerTest", "ConditionalTestLogic"]


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("eval_dir", nargs="?", default="outputs/eval")
    ap.add_argument("--baseline", default="baseline")
    a = ap.parse_args()
    drift = json.load(open(os.path.join(a.eval_dir, "drift_summary.json")))
    smells = json.load(open(os.path.join(a.eval_dir, "smells_summary.json")))
    methods = [a.baseline] + sorted(m for m in drift if m != a.baseline)
    L = ["### TABLE IV (Section V.A.2) — Outcome per pair", "",
         "| Method | DETECT (RCR) | NEUTRAL (SDR) | BROKEN (BR) | OTHER (OR) |", "|---|---|---|---|---|"]
    for m in methods:
        d = drift[m]; N = d["pairs_evaluated"]; oc = d["outcome_counts"]
        cell = lambda k: f"{oc[k]}/{N} ({100 * oc[k] / N:.1f}%)"
        L.append(f"| {m} | {cell('DETECT')} | {cell('NEUTRAL')} | {cell('BROKEN')} | {cell('OTHER')} |")
    L += ["", "Exact McNemar test, DETECT vs. not DETECT, paired by pair id:", ""]
    base = {p["pair"]: p["outcome"] == "DETECT" for p in drift[a.baseline]["per_pair"]}
    for m in methods[1:]:
        other = {p["pair"]: p["outcome"] == "DETECT" for p in drift[m]["per_pair"]}
        common = sorted(set(base) & set(other))
        b = sum(other[p] and not base[p] for p in common)   # pipeline detects, baseline not
        c = sum(base[p] and not other[p] for p in common)   # baseline detects, pipeline not
        moved = [p for p in common if other[p] != base[p]]
        L.append(f"- {m} vs {a.baseline}: discordant b = {b}, c = {c}, p = {mcnemar_exact(b, c):.4f}"
                 f" (pairs that changed group: {', '.join(moved) or 'none'})")
    L += ["", "### TABLE V (Section V.A.3) — Test smells", "",
          "| Method | Test functions | SD | STR | " + " | ".join(COLS) + " |",
          "|---|---|---|---|" + "---|" * len(COLS)]
    for m in methods:
        s = smells.get(m)
        if not s:
            continue
        n = s["n_tests"]
        L.append(f"| {m} | {n} | {s['total_smell_instances'] / n:.2f} | "
                 f"{s['smelly_tests']}/{n} ({100 * s['smelly_tests'] / n:.1f}%) | "
                 + " | ".join(str(s["by_type"].get(c, 0)) for c in COLS) + " |")
    other_types = sorted({t for m in methods if m in smells for t, v in smells[m]["by_type"].items()
                          if v and t not in COLS})
    if other_types:
        L.append("")
        L.append("Other smell types present: " + ", ".join(
            f"{t} ({', '.join(f'{m}={smells[m]['by_type'][t]}' for m in methods if m in smells)})"
            for t in other_types))
    out = os.path.join(a.eval_dir, "tables_VA.md")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
