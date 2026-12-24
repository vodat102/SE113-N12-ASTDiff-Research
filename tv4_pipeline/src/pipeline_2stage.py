"""2-Stage ΔAST-Augmented Pipeline:
Stage 1: ΔAST + After context -> Structured Intent Rationale
Stage 2: Intent Rationale + Signature -> Pytest Regression Suite (No Smell)
"""
import argparse
import ast
import json
import os
import sys
from pathlib import Path
from typing import Optional

CURRENT_DIR = Path(__file__).resolve().parent
TV4_ROOT = CURRENT_DIR.parent
STAGE1_PROMPT_PATH = CURRENT_DIR / "prompts" / "stage1_rationale.txt"
STAGE2_PROMPT_PATH = CURRENT_DIR / "prompts" / "stage2_pytest.txt"


def _resolve_tv3_root() -> Path:
    candidates = [
        TV4_ROOT.parent / "tv3_astdiff",  # repo layout: SE113-N12-ASTDiff-Research/
        TV4_ROOT / "tv3_readonly" / "tv3_astdiff",
        TV4_ROOT.parent / "TV3" / "TV3_ASTDiff_Dataset" / "tv3_astdiff",
        TV4_ROOT.parent / "Nội dung hoàn thành của TV3" / "TV3_ASTDiff_Dataset" / "tv3_astdiff",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


_REPO_INPUTS = TV4_ROOT.parent / "experiments" / "extraction" / "llm_inputs.jsonl"
DEFAULT_INPUTS_PATH = (
    _REPO_INPUTS if _REPO_INPUTS.exists()
    else _resolve_tv3_root() / "outputs" / "llm_inputs.jsonl"
)

from llm_client import call_llm, extract_code_block


def load_pairs(inputs_path: Path):
    if not inputs_path.exists():
        raise FileNotFoundError(f"Input file not found at: {inputs_path}")
    pairs = []
    with open(inputs_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                pairs.append(json.loads(line))
    return pairs


def extract_signatures_and_docstrings(code: str) -> str:
    """Extract only signatures and docstrings of all functions in the code to prevent semantic drift."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return code

    lines = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            doc = ast.get_docstring(node)
            body = []
            if doc:
                body.append(ast.Expr(value=ast.Constant(value=doc)))
            body.append(ast.Pass())
            node.body = body
            ast.fix_missing_locations(node)
            lines.append(ast.unparse(node))
        elif isinstance(node, ast.ClassDef):
            lines.append(f"class {node.name}:\n    pass")
    return "\n\n".join(lines) if lines else code


def run_pipeline_for_pair(
    pair: dict,
    output_root: Path,
    mock: bool = False,
    version: str = "v1",
    outputs_dir: Optional[Path] = None,
):
    """Run full 2-stage pipeline for a single pair (v1 or v2)."""
    pair_id = pair["id"]
    entry_function = pair["entry"]
    after_code = pair["after_code"]
    delta_ast = pair["delta_ast"]

    method_name = "astdiff_v2" if version == "v2" else "astdiff"
    s1_prompt_path = CURRENT_DIR / "prompts" / ("stage1_rationale_v2.txt" if version == "v2" else "stage1_rationale.txt")
    s2_prompt_path = CURRENT_DIR / "prompts" / ("stage2_pytest_v2.txt" if version == "v2" else "stage2_pytest.txt")

    base_outputs_dir = outputs_dir if outputs_dir is not None else (output_root / "outputs")
    pair_out_dir = base_outputs_dir / method_name / pair_id
    pair_out_dir.mkdir(parents=True, exist_ok=True)

    # ---------------- STAGE 1: Intent Rationale ----------------
    print(f"[{method_name.upper()}] Stage 1 (Rationale) for {pair_id} (mock={mock})...")
    with open(s1_prompt_path, "r", encoding="utf-8") as f:
        stage1_template = f.read()

    stage1_prompt = stage1_template.format(
        after_code=after_code,
        delta_ast=delta_ast,
        entry_function=entry_function
    )

    res_stage1 = call_llm(prompt=stage1_prompt, entry_function=entry_function, pair_id=pair_id, mock=mock)
    rationale_text = res_stage1["text"]

    with open(pair_out_dir / "raw_stage1.txt", "w", encoding="utf-8") as f:
        f.write(rationale_text)
    with open(pair_out_dir / "rationale.md", "w", encoding="utf-8") as f:
        f.write(rationale_text)

    # ---------------- STAGE 2: Pytest Generation ----------------
    print(f"[{method_name.upper()}] Stage 2 (Pytest) for {pair_id} (mock={mock})...")
    function_signature = extract_signatures_and_docstrings(after_code)

    with open(s2_prompt_path, "r", encoding="utf-8") as f:
        stage2_template = f.read()

    stage2_prompt = stage2_template.format(
        rationale=rationale_text,
        function_signature=function_signature,
        entry_function=entry_function
    )

    res_stage2 = call_llm(prompt=stage2_prompt, entry_function=entry_function, pair_id=pair_id, mock=mock)
    test_code = extract_code_block(res_stage2["text"])

    with open(pair_out_dir / "raw_stage2.txt", "w", encoding="utf-8") as f:
        f.write(res_stage2["text"])
    test_file = pair_out_dir / "test_generated.py"
    with open(test_file, "w", encoding="utf-8") as f:
        f.write(test_code + "\n")

    # Compatibility directory for TV3's drift_eval
    compat_folder = "delta_ast_v2" if version == "v2" else "delta_ast"
    compat_dir = output_root / "generated_tests" / compat_folder / pair_id
    compat_dir.mkdir(parents=True, exist_ok=True)
    with open(compat_dir / "test_generated.py", "w", encoding="utf-8") as f:
        f.write(test_code + "\n")

    tot_tokens_in = res_stage1["tokens_in"] + res_stage2["tokens_in"]
    tot_tokens_out = res_stage1["tokens_out"] + res_stage2["tokens_out"]
    tot_latency = round(res_stage1["latency_s"] + res_stage2["latency_s"], 3)

    print(f"[{method_name.upper()}] Completed {pair_id}: {test_file} (model: {res_stage2['model']}, status: {res_stage2['status']}, total latency: {tot_latency}s, tokens: {tot_tokens_in}in/{tot_tokens_out}out)")
    return {
        "pair_id": pair_id,
        "method": method_name,
        "tokens_in": tot_tokens_in,
        "tokens_out": tot_tokens_out,
        "latency_s": tot_latency,
        "status": res_stage2["status"],
        "test_file": str(test_file)
    }


def main():
    parser = argparse.ArgumentParser(description="2-Stage ΔAST Pipeline (TV4)")
    parser.add_argument("--pair", type=str, help="Specific pair ID (e.g. P01_late_checkout_fee)")
    parser.add_argument("--all", action="store_true", help="Run on all 15 pairs")
    parser.add_argument("--v2", action="store_true", help="Use v2 prompt templates with enhanced boundary constraints")
    parser.add_argument("--mock", action="store_true", help="Run in mock mode (no API key required)")
    parser.add_argument("--inputs", type=str, default=str(DEFAULT_INPUTS_PATH), help="Path to llm_inputs.jsonl")
    args = parser.parse_args()

    pairs = load_pairs(Path(args.inputs))
    if args.pair:
        matched = [p for p in pairs if p["id"] == args.pair]
        if not matched:
            print(f"Error: Pair {args.pair} not found.")
            sys.exit(1)
        target_pairs = matched
    elif args.all:
        target_pairs = pairs
    else:
        target_pairs = pairs[:1]

    version = "v2" if args.v2 else "v1"
    for p in target_pairs:
        run_pipeline_for_pair(p, TV4_ROOT, mock=args.mock, version=version)


if __name__ == "__main__":
    main()
