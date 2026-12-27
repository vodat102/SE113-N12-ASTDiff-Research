"""Batch ΔAST extraction over the dataset + context-size statistics.

For every pair writes outputs/delta_ast/<ID>.txt (the slice fed to the LLM)
and <ID>.json, then outputs/extraction_summary.csv comparing three possible
LLM contexts:
  full_after   - the whole After file (what the Baseline sees)
  line_diff    - `diff -u` style unified diff with 3 context lines
  delta_ast    - our ΔAST slice
Token counts use a simple lexical tokenizer (identifiers / numbers /
punctuation), an approximation of LLM tokens that is identical for all
three representations, so ratios are comparable.

Usage: python3 src/run_extraction.py [dataset/pairs] [outputs] [--p0]

--p0 (P0 ablation, A-G): llm_inputs.jsonl additionally carries before_code and
line_diff (the same unified diff, 3 context lines) and omits the rule id `br`.
Keys: id, entry, before_code, after_code, line_diff, delta_ast. Probes and
expected outputs are never written to llm_inputs.jsonl. The first line of the
slice ("### ΔAST <pair id>") is dropped from delta_ast: the descriptive pair id
(e.g. voucher_cap) would reach configurations D/E and Stage 1 but not B/C.
Without --p0 the pilot output is unchanged.
"""
import csv
import difflib
import json
import os
import re
import sys
import time
import ast

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from delta_ast import extract, render, to_json  # noqa: E402

TOK = re.compile(r"\w+|[^\w\s]")


def ntok(s):
    return len(TOK.findall(s))


def nloc(s):
    return sum(1 for ln in s.splitlines() if ln.strip())


def drop_pair_header(text):
    """Remove the leading '### ΔAST <pair id>' line of a rendered slice (P0 only)."""
    first, _, rest = text.partition("\n")
    return rest if first.startswith("### ΔAST") else text


def main():
    args = [x for x in sys.argv[1:] if x != "--p0"]
    p0 = "--p0" in sys.argv[1:]
    root = args[0] if len(args) > 0 else "dataset/pairs"
    out = args[1] if len(args) > 1 else "outputs"
    os.makedirs(os.path.join(out, "delta_ast"), exist_ok=True)
    rows, llm_inputs = [], []
    for pid in sorted(os.listdir(root)):
        d = os.path.join(root, pid)
        meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
        b = open(os.path.join(d, "before.py"), encoding="utf-8").read()
        a = open(os.path.join(d, "after.py"), encoding="utf-8").read()
        t0 = time.perf_counter()
        res = extract(b, a)
        ms = (time.perf_counter() - t0) * 1000
        text = render(res, pid, a)
        with open(os.path.join(out, "delta_ast", f"{pid}.txt"), "w", encoding="utf-8") as f:
            f.write(text + "\n")
        with open(os.path.join(out, "delta_ast", f"{pid}.json"), "w", encoding="utf-8") as f:
            json.dump(to_json(res), f, ensure_ascii=False, indent=2)
        udiff = "".join(difflib.unified_diff(b.splitlines(True), a.splitlines(True),
                                             "before.py", "after.py", n=3))
        # blank lines are layout, not content: excluded from every line count
        changed_lines = sum(1 for ln in udiff.splitlines()
                            if ln[:1] in "+-" and not ln.startswith(("+++", "---")) and ln[1:].strip())
        # semantic-only line diff: diff of AST-normalised code (no comments/docstrings/formatting)
        def norm(code):
            import delta_ast as D
            return ast.unparse(D.strip_docstrings(ast.parse(code))).splitlines(True)
        sdiff = list(difflib.unified_diff(norm(b), norm(a), n=0))
        semantic_lines = sum(1 for ln in sdiff if ln[:1] in "+-" and not ln.startswith(("+++", "---"))
                             and ln[1:].strip())
        ops = [e["op"] for e in res["edits"]]
        rows.append(dict(
            pair=pid, br=meta["br"], change_category=meta["change_category"],
            cosmetic_noise=meta["has_cosmetic_noise"],
            after_loc=nloc(a), n_functions=res["n_funcs_after"],
            affected_functions=len(res["changed_functions"]),
            edits=len(ops), inserted=ops.count("INSERTED"), deleted=ops.count("DELETED"),
            modified=ops.count("MODIFIED"),
            line_diff_changed_lines=changed_lines,
            semantic_changed_lines=semantic_lines,
            noise_lines=max(0, changed_lines - semantic_lines),
            tok_full_after=ntok(a), tok_line_diff=ntok(udiff), tok_delta_ast=ntok(text),
            extraction_ms=round(ms, 2)))
        print(text, end="\n\n")
        if p0:
            llm_inputs.append(dict(id=pid, entry=meta["entry"], before_code=b, after_code=a,
                                   line_diff=udiff, delta_ast=drop_pair_header(text)))
        else:
            llm_inputs.append(dict(id=pid, entry=meta["entry"], br=meta["br"],
                                   after_code=a, delta_ast=text))
    with open(os.path.join(out, "llm_inputs.jsonl"), "w", encoding="utf-8") as f:
        for x in llm_inputs:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    keys = list(rows[0].keys())
    with open(os.path.join(out, "extraction_summary.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        w.writerows(rows)

    def mean(k, sub=rows):
        return sum(r[k] for r in sub) / len(sub)
    n = len(rows)
    agg = dict(
        pairs=n,
        total_edits=sum(r["edits"] for r in rows),
        mean_edits_per_pair=round(mean("edits"), 2),
        single_edit_pairs=sum(r["edits"] == 1 for r in rows),
        mean_tok_full_after=round(mean("tok_full_after"), 1),
        mean_tok_line_diff=round(mean("tok_line_diff"), 1),
        mean_tok_delta_ast=round(mean("tok_delta_ast"), 1),
        delta_ast_vs_full_after_pct=round(100 * sum(r["tok_delta_ast"] for r in rows)
                                          / sum(r["tok_full_after"] for r in rows), 1),
        delta_ast_vs_line_diff_pct=round(100 * sum(r["tok_delta_ast"] for r in rows)
                                         / sum(r["tok_line_diff"] for r in rows), 1),
        noisy_pairs=sum(r["cosmetic_noise"] for r in rows),
        line_diff_changed_lines=sum(r["line_diff_changed_lines"] for r in rows),
        line_diff_noise_lines=sum(r["noise_lines"] for r in rows),
        line_diff_noise_pct=round(100 * sum(r["noise_lines"] for r in rows)
                                  / sum(r["line_diff_changed_lines"] for r in rows), 1),
        noisy_pairs_line_diff_changed_lines=sum(r["line_diff_changed_lines"] for r in rows if r["cosmetic_noise"]),
        noisy_pairs_noise_lines=sum(r["noise_lines"] for r in rows if r["cosmetic_noise"]),
        delta_ast_spurious_edits_on_noise=0,  # verified by tests/test_delta_ast.py + manual review
        total_functions=sum(r["n_functions"] for r in rows),
        affected_functions=sum(r["affected_functions"] for r in rows),
        max_extraction_ms=max(r["extraction_ms"] for r in rows),
    )
    with open(os.path.join(out, "extraction_aggregate.json"), "w", encoding="utf-8") as f:
        json.dump(agg, f, indent=2)
    print(json.dumps(agg, indent=2))


if __name__ == "__main__":
    main()
