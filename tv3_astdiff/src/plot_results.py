"""Bar charts for Section V.A: Baseline vs ΔAST pipeline.

Reads outputs/eval/drift_summary.json and outputs/eval/smells_summary.json
and writes two PNG (300 dpi) + PDF figures to outputs/figures/:
  fig_semantic_drift.(png|pdf) - Semantic Drift Rate, Regression Catch Rate,
                                 Stale-Oracle pair rate, Valid-test rate (%)
  fig_test_smells.(png|pdf)    - smell instances per type (only types that occur)

Method folder names are mapped to labels with --labels, default:
  baseline=Baseline  delta_ast=ΔAST pipeline

Palette: validated categorical slots 1-2 (#2a78d6 blue, #eb6834 orange);
the Baseline bars also carry a 45° hatch so the figure survives
grayscale printing and colour-vision deficiencies.

Usage: python3 src/plot_results.py [outputs/eval] [outputs/figures] [--watermark TEXT]
"""
import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

COLORS = ["#eb6834", "#2a78d6", "#1baf7a"]   # baseline, ours v1, ours v2
HATCH = ["////", None, ".."]
INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e4e3de"
LABELS = {"baseline": "Baseline", "delta_ast": "ΔAST pipeline",
          "delta_ast_v1": "ΔAST v1", "delta_ast_v2": "ΔAST v2"}


def style(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelcolor=INK, length=0)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def grouped(ax, cats, series, ylabel, fmt):
    n = len(series)
    width = 0.8 / n
    for k, (name, vals) in enumerate(series):
        xs = [i + (k - (n - 1) / 2) * width for i in range(len(cats))]
        bars = ax.bar(xs, vals, width * 0.92, color=COLORS[k % 3], hatch=HATCH[k % 3],
                      edgecolor="white", linewidth=0.6, label=name, zorder=2)
        for b, v in zip(bars, vals):
            ax.annotate(fmt(v), (b.get_x() + b.get_width() / 2, b.get_height()),
                        xytext=(0, 3), textcoords="offset points", ha="center",
                        va="bottom", fontsize=8, color=INK)
    ax.set_xticks(range(len(cats)))
    ax.set_xticklabels(cats, fontsize=9)
    ax.set_ylabel(ylabel, color=INK, fontsize=9)
    style(ax)
    ax.legend(frameon=False, fontsize=8.5, loc="lower right", bbox_to_anchor=(1.0, 1.0),
              ncol=len(series), borderaxespad=0.2)


def watermark(fig, text):
    if text:
        fig.text(0.5, 0.5, text, ha="center", va="center", fontsize=28, color="#c9c8c2",
                 alpha=0.6, rotation=20, zorder=10)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("eval_dir", nargs="?", default="outputs/eval")
    ap.add_argument("fig_dir", nargs="?", default="outputs/figures")
    ap.add_argument("--labels", nargs="*", default=[])
    ap.add_argument("--watermark", default="")
    a = ap.parse_args()
    labels = dict(LABELS, **dict(x.split("=", 1) for x in a.labels))
    os.makedirs(a.fig_dir, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans"})

    drift = json.load(open(os.path.join(a.eval_dir, "drift_summary.json")))
    methods = [m for m in labels if m in drift] + [m for m in drift if m not in labels]
    cats = ["DETECT\n(RCR)", "NEUTRAL\n(SDR)", "BROKEN\n(BR)", "OTHER\n(OR)"]
    for m in methods:
        P = drift[m]["pairs_evaluated"]
        for k in ("DETECT", "NEUTRAL", "BROKEN", "OTHER"):
            drift[m]["_" + k] = 100 * drift[m]["outcome_counts"][k] / P
    keys = ["_DETECT", "_NEUTRAL", "_BROKEN", "_OTHER"]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    grouped(ax, cats, [(labels.get(m, m), [drift[m][k] for k in keys]) for m in methods],
            "% of pairs", lambda v: f"{v:.0f}%")
    ax.set_ylim(0, 110)
    n = drift[methods[0]]["pairs_evaluated"]
    ax.set_title(f"Outcome per pair (n = {n})", fontsize=10, color=INK, loc="left", pad=8)
    watermark(fig, a.watermark)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(a.fig_dir, f"fig_semantic_drift.{ext}"), dpi=300)
    plt.close(fig)

    smells = json.load(open(os.path.join(a.eval_dir, "smells_summary.json")))
    sm = [m for m in methods if m in smells]
    types = [t for t in smells[sm[0]]["by_type"]
             if any(smells[m]["by_type"][t] for m in sm)]
    short = {"AssertionRoulette": "Assertion\nRoulette", "EagerTest": "Eager\nTest",
             "MagicNumberTest": "Magic\nNumber", "ConditionalTestLogic": "Conditional\nLogic",
             "ExceptionHandling": "Exception\nHandling", "RedundantAssertion": "Redundant\nAssert",
             "DuplicateAssert": "Duplicate\nAssert", "UnknownTest": "Unknown\nTest",
             "EmptyTest": "Empty\nTest", "SleepyTest": "Sleepy\nTest", "RedundantPrint": "Redundant\nPrint"}
    fig, ax = plt.subplots(figsize=(max(5.0, 1.0 * len(types) + 2), 3.4))
    grouped(ax, [short.get(t, t) for t in types],
            [(f"{labels.get(m, m)} ({smells[m]['total_smell_instances']} total)",
              [smells[m]["by_type"][t] for t in types]) for m in sm],
            "Tests affected (count)", lambda v: f"{v:d}")
    ax.set_ylim(0, max(max(smells[m]["by_type"][t] for t in types) for m in sm) * 1.25 + 1)
    ax.set_title("Test smells per type", fontsize=10, color=INK, loc="left", pad=8)
    watermark(fig, a.watermark)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(a.fig_dir, f"fig_test_smells.{ext}"), dpi=300)
    plt.close(fig)
    print("figures written to", a.fig_dir)


if __name__ == "__main__":
    main()
