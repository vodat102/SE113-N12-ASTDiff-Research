"""Per-pair outcome table (P01-P15 x runs x methods) from drift_summary.json files.

Usage: python3 src/per_pair_table.py OUT.csv EVAL_RUN1 EVAL_RUN2 ...
Cells: DETECT / NEUTRAL / BROKEN / OTHER (Section IV.C).
"""
import csv
import json
import os
import sys

METHODS = ["baseline", "delta_ast", "delta_ast_v2"]
LABEL = {"baseline": "Baseline", "delta_ast": "v1", "delta_ast_v2": "v2"}


def main():
    out, runs = sys.argv[1], sys.argv[2:]
    data = []
    for r in runs:
        d = json.load(open(os.path.join(r, "drift_summary.json")))
        data.append({m: {p["pair"]: p["outcome"] for p in d[m]["per_pair"]} for m in METHODS})
    pairs = sorted(data[0]["baseline"])
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Pair"] + [f"Run{i} {LABEL[m]}" for i in range(1, len(runs) + 1) for m in METHODS])
        for p in pairs:
            w.writerow([p] + [d[m][p] for d in data for m in METHODS])
    print(f"wrote {out}: {len(pairs)} pairs x {len(runs)} runs")


if __name__ == "__main__":
    main()
