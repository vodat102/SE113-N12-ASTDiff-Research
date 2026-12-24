"""Run the smell detector over generated_tests/<method>/<PAIR>/ for every method.

Writes outputs/eval/smells_summary.json:
  {method: {n_tests, smelly_tests, total_smell_instances, smells_per_test, by_type{...}}}

Usage: python3 src/run_smells.py [generated_tests] [dataset/pairs] [outputs/eval]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from smell_detector import analyse_file, collect, production_functions, summarise  # noqa: E402


def main():
    tests_root = sys.argv[1] if len(sys.argv) > 1 else "generated_tests"
    pairs_root = sys.argv[2] if len(sys.argv) > 2 else "dataset/pairs"
    out_dir = sys.argv[3] if len(sys.argv) > 3 else "outputs/eval"
    os.makedirs(out_dir, exist_ok=True)
    result = {}
    for method in sorted(os.listdir(tests_root)):
        mdir = os.path.join(tests_root, method)
        if not os.path.isdir(mdir):
            continue
        per_test, unparsable = {}, []
        for pid in sorted(os.listdir(mdir)):
            prod = production_functions(os.path.join(pairs_root, pid, "after.py"))
            for f in collect([os.path.join(mdir, pid)]):
                try:
                    for k, v in analyse_file(f, prod).items():
                        per_test[f"{pid}/{os.path.basename(f)}::{k}"] = v
                except SyntaxError:
                    unparsable.append(f"{pid}/{os.path.basename(f)}")  # no test functions to analyse
        result[method] = summarise(per_test) | {"per_test": per_test, "unparsable_files": unparsable}
        s = result[method]
        print(f"{method:12s} tests={s['n_tests']:3d} smelly={s['smelly_tests']:3d} "
              f"instances={s['total_smell_instances']:3d} per_test={s['smells_per_test']}")
    with open(os.path.join(out_dir, "smells_summary.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, default=list)


if __name__ == "__main__":
    main()
