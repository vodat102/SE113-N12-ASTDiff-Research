"""Dataset sanity check: every pair must (1) parse, (2) expose its entry
function in both versions, and (3) show an observable behavioural difference
on at least one probe input. Also writes the ground-truth behaviour table.

Usage: python3 src/validate_dataset.py [dataset/pairs] [outputs/dataset_ground_truth.csv]
"""
import csv
import importlib.util
import json
import os
import sys


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def call(fn, args):
    try:
        return repr(fn(*args))
    except Exception as e:  # behaviour may legitimately be an exception
        return f"raises {type(e).__name__}"


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "dataset/pairs"
    out_csv = sys.argv[2] if len(sys.argv) > 2 else "outputs/dataset_ground_truth.csv"
    rows, ok_all = [], True
    for pid in sorted(os.listdir(root)):
        d = os.path.join(root, pid)
        meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
        b = load(os.path.join(d, "before.py"), f"{pid}_before")
        a = load(os.path.join(d, "after.py"), f"{pid}_after")
        fb, fa = getattr(b, meta["entry"]), getattr(a, meta["entry"])
        diffs = 0
        for args in meta["probes"]:
            rb, ra = call(fb, args), call(fa, args)
            diffs += rb != ra
            rows.append([pid, meta["entry"], json.dumps(args, ensure_ascii=False),
                         rb, ra, "DIFFERENT" if rb != ra else "same"])
        status = "OK" if diffs else "FAIL (no observable change)"
        ok_all &= bool(diffs)
        print(f"{pid:32s} {meta['change_category']:40s} {diffs}/{len(meta['probes'])} probes differ  {status}")
    os.makedirs(os.path.dirname(out_csv) or ".", exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pair", "entry", "probe_args", "before_output", "after_output", "verdict"])
        w.writerows(rows)
    print("ALL PAIRS VALID" if ok_all else "SOME PAIRS INVALID")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
