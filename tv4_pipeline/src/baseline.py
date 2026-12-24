"""Baseline LLM test generator.

Inputs: ONLY the After version of the code (no Before, no diff, no delta_ast).
Output: pytest regression test suite saved to outputs/baseline/<pair_id>/.
"""
import argparse
import json
import os
import sys
from pathlib import Path
from typing import Optional

# Paths relative to TV4 directory
CURRENT_DIR = Path(__file__).resolve().parent
TV4_ROOT = CURRENT_DIR.parent
PROMPT_TEMPLATE_PATH = CURRENT_DIR / "prompts" / "baseline.txt"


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
    """Load pairs from TV3's llm_inputs.jsonl."""
    if not inputs_path.exists():
        raise FileNotFoundError(f"Input file not found at: {inputs_path}")
    pairs = []
    with open(inputs_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                pairs.append(json.loads(line))
    return pairs


def run_baseline_for_pair(
    pair: dict,
    output_root: Path,
    mock: bool = False,
    outputs_dir: Optional[Path] = None,
):
    """Run baseline test generation for a single pair."""
    pair_id = pair["id"]
    entry_function = pair["entry"]
    after_code = pair["after_code"]

    with open(PROMPT_TEMPLATE_PATH, "r", encoding="utf-8") as f:
        template = f.read()

    prompt = template.format(
        after_code=after_code,
        entry_function=entry_function
    )

    print(f"[Baseline] Generating test for {pair_id} (target: {entry_function}, mock={mock})...")
    res = call_llm(prompt=prompt, entry_function=entry_function, pair_id=pair_id, mock=mock)

    base_outputs_dir = outputs_dir if outputs_dir is not None else (output_root / "outputs")
    pair_out_dir = base_outputs_dir / "baseline" / pair_id
    pair_out_dir.mkdir(parents=True, exist_ok=True)

    # Save raw response
    with open(pair_out_dir / "raw_response.txt", "w", encoding="utf-8") as f:
        f.write(res["text"])

    # Extract and save generated test
    code = extract_code_block(res["text"])
    test_file = pair_out_dir / "test_generated.py"
    with open(test_file, "w", encoding="utf-8") as f:
        f.write(code + "\n")

    # Also save to generated_tests/baseline/<pair_id>/test_generated.py for direct compatibility with TV3's drift_eval
    compat_dir = output_root / "generated_tests" / "baseline" / pair_id
    compat_dir.mkdir(parents=True, exist_ok=True)
    with open(compat_dir / "test_generated.py", "w", encoding="utf-8") as f:
        f.write(code + "\n")

    print(f"[Baseline] Saved: {test_file} (model: {res['model']}, status: {res['status']}, latency: {res['latency_s']}s, tokens_in: {res['tokens_in']}, tokens_out: {res['tokens_out']})")
    return {
        "pair_id": pair_id,
        "method": "baseline",
        "tokens_in": res["tokens_in"],
        "tokens_out": res["tokens_out"],
        "latency_s": res["latency_s"],
        "status": res["status"],
        "test_file": str(test_file)
    }


def main():
    parser = argparse.ArgumentParser(description="Baseline LLM Test Generator (TV4)")
    parser.add_argument("--pair", type=str, help="Specific pair ID (e.g. P01_late_checkout_fee)")
    parser.add_argument("--all", action="store_true", help="Run on all 15 pairs")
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
        # Default to first pair
        target_pairs = pairs[:1]

    for p in target_pairs:
        run_baseline_for_pair(p, TV4_ROOT, mock=args.mock)


if __name__ == "__main__":
    main()
