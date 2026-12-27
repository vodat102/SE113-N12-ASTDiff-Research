"""Count API calls, retries, tokens and cost of a P0 run from requests.jsonl (no API call).

Usage (from the repository root):
  python tv4_pipeline/summarize_requests.py experiments/p0/requests.jsonl \
      --price-in <USD per 1M input tokens> --price-out <USD per 1M output tokens>

Records marked "propagated" are copies of a Stage 1 failure, not API calls, and are skipped.
Thinking tokens are priced as output tokens. Calls that returned no token counts are reported
in `calls_without_tokens`; their tokens and cost are unknown and are not included.
"""
import argparse
import json
from pathlib import Path
from typing import Any, Dict, Optional

FIELDS = ("calls", "retries", "failed_calls", "calls_without_tokens",
          "input_tokens", "output_tokens", "thoughts_tokens")


def summarize(path: Path, price_in: Optional[float] = None, price_out: Optional[float] = None) -> Dict[str, Any]:
    """Return totals for Stage 1, for each arm of Stage 2, and overall."""
    groups: Dict[str, Dict[str, Any]] = {}
    dates, versions = [], set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec.get("propagated") or rec["attempt"] == 0:  # attempt 0: stopped before any call
                continue
            name = "stage1" if rec["stage"] == "stage1_rationale" else str(rec["slot_id"]).rsplit("-", 1)[1]
            dates.append(rec["started_at"])
            if rec.get("model_version"):
                versions.add(rec["model_version"])
            for key in (name, "total"):
                g = groups.setdefault(key, dict.fromkeys(FIELDS, 0))
                g["calls"] += 1
                g["retries"] += rec["attempt"] > 1
                g["failed_calls"] += bool(rec.get("error"))
                g["calls_without_tokens"] += rec.get("input_tokens") is None
                for field in ("input_tokens", "output_tokens", "thoughts_tokens"):
                    g[field] += rec.get(field) or 0
    if price_in is not None and price_out is not None:
        for g in groups.values():
            out = g["output_tokens"] + g["thoughts_tokens"]
            g["cost_usd"] = round((g["input_tokens"] * price_in + out * price_out) / 1e6, 4)
    order = sorted(groups, key=lambda k: (k == "total", k != "stage1", k))
    return {
        "first_call": min(dates, default=None),
        "last_call": max(dates, default=None),
        "model_versions": sorted(versions),
        "price_usd_per_1m": {"input": price_in, "output": price_out},
        "groups": {k: groups[k] for k in order},
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("requests", type=Path)
    ap.add_argument("--price-in", type=float, default=None)
    ap.add_argument("--price-out", type=float, default=None)
    a = ap.parse_args()
    if (a.price_in is None) != (a.price_out is None):
        ap.error("give both --price-in and --price-out, or neither")
    print(json.dumps(summarize(a.requests, a.price_in, a.price_out), indent=2))


if __name__ == "__main__":
    main()
