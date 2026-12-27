"""P0 arm configuration, input whitelisting, and prompt rendering (A-G)."""
import ast
import json
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from pipeline_2stage import extract_signatures_and_docstrings

ALLOWED_ARMS: Tuple[str, ...] = ("A", "B", "C", "D", "E", "F", "G")
RATIONALE_ARMS: Tuple[str, ...] = ("E", "F", "G")
NON_RATIONALE_ARMS: Tuple[str, ...] = ("A", "B", "C", "D")
ALLOWED_INPUT_KEYS: Tuple[str, ...] = (
    "id",
    "entry",
    "before_code",
    "after_code",
    "line_diff",
    "delta_ast",
)

PROMPTS_P0_DIR = Path(__file__).resolve().parent / "prompts" / "p0"
TEST_BASE_PROMPT_PATH = PROMPTS_P0_DIR / "test_base.txt"
RATIONALE_PROMPT_PATH = PROMPTS_P0_DIR / "rationale.txt"
ANTI_SMELL_PROMPT_PATH = PROMPTS_P0_DIR / "anti_smell.txt"


class SignatureExtractionError(ValueError):
    """Raised when after_code cannot be safely stripped to signatures and docstrings."""


def sanitize_pair_input(raw_pair: Mapping[str, Any]) -> Dict[str, str]:
    """Return a strict whitelist copy of a pair record from llm_inputs.jsonl."""
    missing = [k for k in ALLOWED_INPUT_KEYS if k not in raw_pair]
    if missing:
        raise ValueError(f"Pair input missing required keys {missing}: id={raw_pair.get('id')!r}")
    sanitized: Dict[str, str] = {}
    for key in ALLOWED_INPUT_KEYS:
        val = raw_pair[key]
        if not isinstance(val, str):
            raise ValueError(f"Pair input field {key!r} must be str, got {type(val).__name__}")
        sanitized[key] = val
    leaking = [k for k in ALLOWED_INPUT_KEYS if k != "id" and sanitized["id"] in sanitized[k]]
    if leaking:
        raise ValueError(
            f"Pair id {sanitized['id']!r} leaks into prompt field(s) {leaking}; "
            "regenerate llm_inputs.jsonl with run_extraction.py --p0."
        )
    return sanitized


def load_p0_inputs(inputs_path: Path) -> Dict[str, Dict[str, str]]:
    """Load and whitelist all pairs from llm_inputs.jsonl keyed by pair id."""
    if not inputs_path.exists():
        raise FileNotFoundError(f"P0 inputs file not found: {inputs_path}")
    pairs_by_id: Dict[str, Dict[str, str]] = {}
    with open(inputs_path, "r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            if not line.strip():
                continue
            raw = json.loads(line)
            clean = sanitize_pair_input(raw)
            pid = clean["id"]
            if pid in pairs_by_id:
                raise ValueError(f"Duplicate pair id {pid!r} in {inputs_path} at line {line_no}")
            pairs_by_id[pid] = clean
    return pairs_by_id


def load_p0_plan(plan_path: Path) -> List[Dict[str, Any]]:
    """Load and validate plan.jsonl, sorted by 'order'."""
    if not plan_path.exists():
        raise FileNotFoundError(f"P0 plan file not found: {plan_path}")
    rows: List[Dict[str, Any]] = []
    seen_slots = set()
    rationale_owners: Dict[Tuple[int, str], str] = {}

    with open(plan_path, "r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            if not line.strip():
                continue
            row = json.loads(line)
            for req in ("order", "slot_id", "run", "pair", "arm", "rationale_id"):
                if req not in row:
                    raise ValueError(f"Plan line {line_no} missing required key {req!r}")
            slot_id = row["slot_id"]
            if not slot_id or slot_id in seen_slots:
                raise ValueError(f"Invalid or duplicate slot_id {slot_id!r} at line {line_no}")
            seen_slots.add(slot_id)

            arm = row["arm"]
            if arm not in ALLOWED_ARMS:
                raise ValueError(f"Invalid arm {arm!r} at line {line_no}; expected one of {ALLOWED_ARMS}")

            rationale_id = row["rationale_id"]
            run_pair_key = (int(row["run"]), str(row["pair"]))
            if arm in RATIONALE_ARMS:
                if not rationale_id or not isinstance(rationale_id, str):
                    raise ValueError(f"Arm {arm} requires non-empty rationale_id at line {line_no}")
                prev = rationale_owners.get(run_pair_key)
                if prev is not None and prev != rationale_id:
                    raise ValueError(
                        f"Inconsistent rationale_id for {run_pair_key}: {prev!r} vs {rationale_id!r}"
                    )
                rationale_owners[run_pair_key] = rationale_id
            else:
                if rationale_id is not None:
                    raise ValueError(
                        f"Arm {arm} must have rationale_id=None at line {line_no}, got {rationale_id!r}"
                    )
            rows.append(row)

    rows.sort(key=lambda r: int(r["order"]))
    return rows


def verify_plan_and_inputs(
    plan_rows: Sequence[Mapping[str, Any]],
    inputs_by_id: Mapping[str, Mapping[str, str]],
) -> None:
    """Ensure 100% match between pair IDs in plan.jsonl and llm_inputs.jsonl."""
    plan_pairs = {str(r["pair"]) for r in plan_rows}
    input_pairs = set(inputs_by_id.keys())
    if plan_pairs != input_pairs:
        missing_in_inputs = sorted(plan_pairs - input_pairs)
        extra_in_inputs = sorted(input_pairs - plan_pairs)
        raise ValueError(
            "Mismatch between plan pairs and input IDs: "
            f"missing_in_inputs={missing_in_inputs}, extra_in_inputs={extra_in_inputs}"
        )


def extract_p0_signatures_and_docstrings(after_code: str) -> str:
    """Reuse pipeline_2stage.extract_signatures_and_docstrings(), blocking raw fallback on error."""
    try:
        parsed_input = ast.parse(after_code)
    except SyntaxError as exc:
        raise SignatureExtractionError(
            f"Failed to parse after_code for signature extraction: {exc}"
        ) from exc

    has_defs = any(
        isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        for node in parsed_input.body
    )
    if not has_defs:
        raise SignatureExtractionError(
            "No function or class definitions found in after_code; refusing raw fallback."
        )

    extracted = extract_signatures_and_docstrings(after_code)

    try:
        parsed_out = ast.parse(extracted)
    except SyntaxError as exc:
        raise SignatureExtractionError(
            f"Extracted signatures failed AST parse: {exc}"
        ) from exc

    for node in parsed_out.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for idx, stmt in enumerate(node.body):
                is_docstring = (
                    idx == 0
                    and isinstance(stmt, ast.Expr)
                    and isinstance(stmt.value, ast.Constant)
                    and isinstance(stmt.value.value, str)
                )
                if not is_docstring and not isinstance(stmt, ast.Pass):
                    raise SignatureExtractionError(
                        f"Function body was not stripped cleanly for {node.name}; refusing raw fallback."
                    )
        elif isinstance(node, ast.ClassDef):
            if not all(isinstance(stmt, ast.Pass) for stmt in node.body):
                raise SignatureExtractionError(
                    f"Class body was not stripped cleanly for {node.name}; refusing raw fallback."
                )
        else:
            raise SignatureExtractionError(
                f"Unexpected top-level statement {type(node).__name__} in extracted signatures."
            )

    return extracted


def _format_code_block(label: str, code: str, lang: str = "python") -> str:
    return f"### {label}\n```{lang}\n{code.rstrip()}\n```"


def build_stage1_context(pair_input: Mapping[str, Any]) -> str:
    """Build Stage 1 context (identical to arm D code context: Before + After + ΔAST)."""
    clean = sanitize_pair_input(pair_input)
    sections = [
        _format_code_block("Before Code", clean["before_code"], "python"),
        _format_code_block("After Code", clean["after_code"], "python"),
        f"### Syntactic Change Slice (ΔAST)\n{clean['delta_ast'].rstrip()}",
    ]
    return "\n\n".join(sections)


def build_stage2_context(
    arm: str,
    pair_input: Mapping[str, Any],
    rationale: Optional[str] = None,
) -> str:
    """Build the {context} block for Stage 2 according to arm A-G whitelist."""
    if arm not in ALLOWED_ARMS:
        raise ValueError(f"Unsupported arm {arm!r}; expected one of {ALLOWED_ARMS}")
    clean = sanitize_pair_input(pair_input)

    if arm == "A":
        sections = [
            _format_code_block("After Code", clean["after_code"], "python"),
        ]
    elif arm == "B":
        sections = [
            _format_code_block("Before Code", clean["before_code"], "python"),
            _format_code_block("After Code", clean["after_code"], "python"),
        ]
    elif arm == "C":
        sections = [
            _format_code_block("Before Code", clean["before_code"], "python"),
            _format_code_block("After Code", clean["after_code"], "python"),
            _format_code_block("Unified Diff", clean["line_diff"], "diff"),
        ]
    elif arm == "D":
        sections = [
            _format_code_block("Before Code", clean["before_code"], "python"),
            _format_code_block("After Code", clean["after_code"], "python"),
            f"### Syntactic Change Slice (ΔAST)\n{clean['delta_ast'].rstrip()}",
        ]
    elif arm == "E":
        if not rationale or not rationale.strip():
            raise ValueError("Arm E requires non-empty rationale.")
        sections = [
            _format_code_block("Before Code", clean["before_code"], "python"),
            _format_code_block("After Code", clean["after_code"], "python"),
            f"### Syntactic Change Slice (ΔAST)\n{clean['delta_ast'].rstrip()}",
            f"### Behavior Rationale\n{rationale.strip()}",
        ]
    elif arm in ("F", "G"):
        if not rationale or not rationale.strip():
            raise ValueError(f"Arm {arm} requires non-empty rationale.")
        signatures = extract_p0_signatures_and_docstrings(clean["after_code"])
        sections = [
            _format_code_block("After Signatures and Docstrings", signatures, "python"),
            f"### Behavior Rationale\n{rationale.strip()}",
        ]
    else:
        raise AssertionError(f"Unhandled arm: {arm}")

    return "\n\n".join(sections)


def load_p0_prompt_templates(
    prompts_dir: Path = PROMPTS_P0_DIR,
) -> Dict[str, str]:
    """Load test_base.txt, rationale.txt, and anti_smell.txt."""
    return {
        "test_base": (prompts_dir / "test_base.txt").read_text(encoding="utf-8"),
        "rationale": (prompts_dir / "rationale.txt").read_text(encoding="utf-8"),
        "anti_smell": (prompts_dir / "anti_smell.txt").read_text(encoding="utf-8").strip(),
    }


def render_stage1_prompt(
    pair_input: Mapping[str, Any],
    prompts_dir: Path = PROMPTS_P0_DIR,
) -> str:
    """Render Stage 1 rationale prompt in a single str.format() pass."""
    clean = sanitize_pair_input(pair_input)
    templates = load_p0_prompt_templates(prompts_dir)
    context = build_stage1_context(clean)
    return templates["rationale"].format(
        entry=clean["entry"],
        context=context,
    ).rstrip() + "\n"


def render_stage2_prompt(
    arm: str,
    pair_input: Mapping[str, Any],
    rationale: Optional[str] = None,
    prompts_dir: Path = PROMPTS_P0_DIR,
) -> str:
    """Render Stage 2 test-generation prompt in a single str.format() pass."""
    clean = sanitize_pair_input(pair_input)
    templates = load_p0_prompt_templates(prompts_dir)
    context = build_stage2_context(arm=arm, pair_input=clean, rationale=rationale)
    rules = "" if arm == "G" else templates["anti_smell"]
    return templates["test_base"].format(
        entry=clean["entry"],
        context=context,
        rules=rules,
    ).rstrip() + "\n"
