"""Aggregate drift/smell results over several independent runs.

Usage: python3 src/aggregate_runs.py OUT_DIR EVAL_RUN1 EVAL_RUN2 ... [--baseline baseline]
Each EVAL_RUNk holds drift_summary.json and smells_summary.json for one run.
Writes OUT_DIR/tables_runs.md, OUT_DIR/runs_summary.json and two figures
(PNG 300 dpi + PDF): fig_outcomes_runs, fig_smells_runs. Bars = mean over runs,
whiskers = min-max over runs.
"""
import argparse
import json
import math
import os
import statistics as st

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = ("DETECT", "NEUTRAL", "BROKEN", "OTHER")
LABELS = {"baseline": "Baseline", "delta_ast": "ΔAST v1", "delta_ast_v2": "ΔAST v2"}
COLORS = ["#eb6834", "#2a78d6", "#1baf7a"]
HATCH = ["////", None, ".."]
INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e4e3de"
SMELLS = ["AssertionRoulette", "MagicNumberTest", "EagerTest", "ConditionalTestLogic"]


def mcnemar(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def fmt(vals, pct_of=None):
    m = st.mean(vals)
    s = f"{m:.1f}" if pct_of is None else f"{m:.1f} ({100 * m / pct_of:.1f}%)"
    return s + f" [{min(vals)}–{max(vals)}]" if pct_of is not None else s


def style(ax):
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelcolor=INK, length=0)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def bars(ax, cats, series, fmtv):
    n = len(series); w = 0.8 / n
    for k, (name, means, lo, hi) in enumerate(series):
        xs = [i + (k - (n - 1) / 2) * w for i in range(len(cats))]
        b = ax.bar(xs, means, w * 0.92, color=COLORS[k % 3], hatch=HATCH[k % 3], edgecolor="white",
                   linewidth=0.6, label=name, zorder=2)
        ax.errorbar(xs, means, yerr=[[m - l for m, l in zip(means, lo)], [h - m for m, h in zip(means, hi)]],
                    fmt="none", ecolor=INK, elinewidth=0.8, capsize=2.5, zorder=3)
        for bb, v, h in zip(b, means, hi):
            ax.annotate(fmtv(v), (bb.get_x() + bb.get_width() / 2, h), xytext=(0, 3),
                        textcoords="offset points", ha="center", va="bottom", fontsize=7.5, color=INK)
    ax.set_xticks(range(len(cats))); ax.set_xticklabels(cats, fontsize=9)
    style(ax)
    ax.legend(frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("runs", nargs="+")
    ap.add_argument("--baseline", default="baseline")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    D = [json.load(open(os.path.join(r, "drift_summary.json"))) for r in a.runs]
    S = [json.load(open(os.path.join(r, "smells_summary.json"))) for r in a.runs]
    R = len(D)
    methods = [a.baseline] + sorted(m for m in D[0] if m != a.baseline)
    N = D[0][a.baseline]["pairs_evaluated"]
    L = [f"### TABLE IV (Section V.A.2) — Outcome per pair, mean over {R} runs [min–max], N = {N} pairs per run", "",
         "| Method | DETECT (RCR) | NEUTRAL (SDR) | BROKEN (BR) | OTHER (OR) |", "|---|---|---|---|---|"]
    summ = {"runs": R, "pairs": N, "methods": {}}
    for m in methods:
        row = {o: [d[m]["outcome_counts"][o] for d in D] for o in OUT}
        summ["methods"][m] = {"outcomes_per_run": row}
        L.append(f"| {LABELS.get(m, m)} | " + " | ".join(fmt(row[o], N) for o in OUT) + " |")
    L += ["", "Per run (DETECT / NEUTRAL / BROKEN / OTHER):", ""]
    for i, d in enumerate(D, 1):
        L.append(f"- Run {i}: " + "; ".join(
            f"{LABELS.get(m, m)} {'/'.join(str(d[m]['outcome_counts'][o]) for o in OUT)}" for m in methods))
    L += ["", f"Exact McNemar test per run, DETECT vs. not DETECT, paired by pair id (vs {LABELS[a.baseline]}):", ""]
    for m in methods[1:]:
        parts = []
        for i, d in enumerate(D, 1):
            base = {p["pair"]: p["outcome"] == "DETECT" for p in d[a.baseline]["per_pair"]}
            oth = {p["pair"]: p["outcome"] == "DETECT" for p in d[m]["per_pair"]}
            b = sum(oth[p] and not base[p] for p in base); c = sum(base[p] and not oth[p] for p in base)
            parts.append(f"run {i}: b={b}, c={c}, p={mcnemar(b, c):.3f}")
            summ["methods"][m].setdefault("mcnemar", []).append({"b": b, "c": c, "p": round(mcnemar(b, c), 4)})
        L.append(f"- {LABELS.get(m, m)}: " + "; ".join(parts))
    # pooled over runs (pair-run units, not independent: descriptive only)
    L += ["", f"Pooled over runs (pair-runs = {N * R}; descriptive, runs are not independent samples):", ""]
    for m in methods:
        tot = {o: sum(d[m]["outcome_counts"][o] for d in D) for o in OUT}
        L.append(f"- {LABELS.get(m, m)}: " + ", ".join(f"{o} {tot[o]}/{N * R}" for o in OUT))
    L += ["", f"### TABLE V (Section V.A.3) — Test smells, mean over {R} runs [min–max]", "",
          "| Method | Test functions | SD (instances / function) | STR (smelly / functions) | "
          + " | ".join(SMELLS) + " |", "|---|---|---|---|" + "---|" * len(SMELLS)]
    for m in methods:
        n = [s[m]["n_tests"] for s in S]; inst = [s[m]["total_smell_instances"] for s in S]
        sm = [s[m]["smelly_tests"] for s in S]
        sd = [i / k for i, k in zip(inst, n)]; sr = [100 * x / k for x, k in zip(sm, n)]
        per = {t: [s[m]["by_type"].get(t, 0) for s in S] for t in SMELLS}
        summ["methods"][m].update(test_functions=n, smell_instances=inst, smelly=sm,
                                  by_type=per, unparsable=[s[m].get("unparsable_files", []) for s in S])
        L.append(f"| {LABELS.get(m, m)} | {st.mean(n):.1f} [{min(n)}–{max(n)}] | {st.mean(sd):.2f} [{min(sd):.2f}–{max(sd):.2f}] | "
                 f"{st.mean(sr):.1f}% [{min(sr):.1f}–{max(sr):.1f}] | "
                 + " | ".join(f"{st.mean(per[t]):.1f}" for t in SMELLS) + " |")
    open(os.path.join(a.out, "tables_runs.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    json.dump(summ, open(os.path.join(a.out, "runs_summary.json"), "w"), indent=2)
    print("\n".join(L))

    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(figsize=(6.6, 3.9))
    ser = []
    for m in methods:
        vals = {o: [100 * d[m]["outcome_counts"][o] / N for d in D] for o in OUT}
        ser.append((LABELS.get(m, m), [st.mean(vals[o]) for o in OUT],
                    [min(vals[o]) for o in OUT], [max(vals[o]) for o in OUT]))
    bars(ax, ["DETECT\n(RCR)", "NEUTRAL\n(SDR)", "BROKEN\n(BR)", "OTHER\n(OR)"], ser, lambda v: f"{v:.0f}%")
    ax.set_ylim(0, 110); ax.set_ylabel("% of pairs", color=INK, fontsize=9)
    ax.set_title(f"Outcome per pair (N = {N}, mean of {R} runs; whiskers = min–max)",
                 fontsize=9.5, color=INK, loc="left", pad=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(a.out, f"fig_outcomes_runs.{ext}"), dpi=300)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.6, 3.9))
    ser = []
    for m in methods:
        sd = [s[m]["total_smell_instances"] / s[m]["n_tests"] for s in S]
        sr = [s[m]["smelly_tests"] / s[m]["n_tests"] for s in S]
        ser.append((LABELS.get(m, m), [st.mean(sd), st.mean(sr)], [min(sd), min(sr)], [max(sd), max(sr)]))
    bars(ax, ["Smell Density\n(instances per test function)", "Smelly Test Ratio\n(share of test functions)"],
         ser, lambda v: f"{v:.2f}")
    ax.set_ylim(0, max(x[3][0] for x in ser) * 1.25)
    ax.set_title(f"Test smells (mean of {R} runs; whiskers = min–max)", fontsize=9.5, color=INK, loc="left", pad=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(a.out, f"fig_smells_runs.{ext}"), dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()
