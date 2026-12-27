"""P0 experiment runner for TV4 (7 arms A-G x 15 pairs x 3 runs = 315 slots)."""
import argparse
from collections import defaultdict
import json
import platform
import sys
import time
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

CURRENT_DIR = Path(__file__).resolve().parent
SRC_DIR = CURRENT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from llm_client import (  # noqa: E402
    P0_DEFAULT_BACKOFF_SCHEDULE,
    P0_DEFAULT_MAX_ATTEMPTS,
    P0_DEFAULT_TEMPERATURE,
    P0_DEFAULT_THINKING_LEVEL,
    P0_DEFAULT_TIMEOUT_S,
    P0_DRY_RUN_REFERENCE_MODEL,
    P0_STAGE_MAX_OUTPUT_TOKENS,
    call_llm_p0,
    extract_code_block,
    get_api_key,
    resolve_p0_live_model,
    sha256_text,
    utc_now_iso,
)
from p0_arms import (  # noqa: E402
    ALLOWED_ARMS,
    PROMPTS_P0_DIR,
    RATIONALE_ARMS,
    SignatureExtractionError,
    load_p0_inputs,
    load_p0_plan,
    render_stage1_prompt,
    render_stage2_prompt,
    verify_plan_and_inputs,
)


# A run stops instead of marking the remaining slots as failed.
ABORT_CLASSES = ("quota", "quota_daily", "config")
MAX_CONSECUTIVE_TRANSIENT_FAILURES = 3
# Environment fields are recorded but do not block --resume.
CONFIG_INFO_ONLY = ("created_at", "environment", "min_interval_s")
# 4.5 s between request starts keeps a run below 15 requests per minute.
DEFAULT_MIN_INTERVAL_S = 4.5


def make_pacer(min_interval_s: float, sleep_fn, clock=time.monotonic):
    """Return a function that waits until min_interval_s has passed since its previous return."""
    last: List[float] = []

    def wait() -> None:
        if last:
            remaining = min_interval_s - (clock() - last[0])
            if remaining > 0:
                sleep_fn(remaining)
        last[:] = [clock()]

    return wait


def _write(path: Path, text: str) -> None:
    """Write UTF-8 text with LF line endings on every platform."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def _file_hash(path: Path) -> str:
    """SHA-256 of a text file after LF normalisation (same convention as MANIFEST.md)."""
    return sha256_text(path.read_text(encoding="utf-8"))


def _environment() -> Dict[str, Any]:
    from importlib import metadata

    versions = {}
    for name in ("google-genai", "pytest"):
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = None
    return {"python": platform.python_version(), "os": platform.platform(), **versions}


def check_run_config(out_root: Path, config: Dict[str, Any], *, resume: bool, dry_run: bool) -> None:
    """Create run_config.json for a new run; on --resume require an identical configuration."""
    config_path = out_root / "run_config.json"
    requests_path = out_root / "requests.jsonl"
    has_results = requests_path.exists() or (out_root / "generated_tests").exists()

    if resume and has_results:
        if not config_path.is_file():
            raise ValueError(f"Cannot --resume: {config_path} is missing, configuration unknown.")
        saved = json.loads(config_path.read_text(encoding="utf-8"))
        diffs = [
            f"{k}: saved={saved.get(k)!r} now={config.get(k)!r}"
            for k in sorted(set(saved) | set(config))
            if k not in CONFIG_INFO_ONLY and saved.get(k) != config.get(k)
        ]
        if diffs:
            raise ValueError("Cannot --resume with a different configuration: " + "; ".join(diffs))
        return
    if has_results:
        if not dry_run:
            raise FileExistsError(
                f"{out_root} already contains P0 results. Use --resume to continue, "
                "or a new --out-root for a new batch. Nothing was overwritten."
            )
        requests_path.unlink(missing_ok=True)  # dry-run output is disposable
    _write(config_path, json.dumps(config, ensure_ascii=False, indent=2) + "\n")


def resolve_out_root(out_root: Path, dry_run: bool) -> Path:
    """Ensure --dry-run always writes inside a _dry_run/ directory."""
    if dry_run:
        return out_root if out_root.name == "_dry_run" else (out_root / "_dry_run")
    return out_root


def load_resume_state(requests_path: Optional[Path]) -> Dict[str, Dict[str, Any]]:
    """Read requests.jsonl into the four maps needed by --resume.

    ok_stage1:  rationale_id -> successful record      ok_stage2:  slot_id -> prompt_hash
    bad_stage1: rationale_id -> error (class response) bad_stage2: slot_id -> error (class response)

    "response" failures are final: the model did answer, so asking again would be re-sampling.
    """
    state: Dict[str, Dict[str, Any]] = {
        "ok_stage1": {}, "ok_stage2": {}, "bad_stage1": {}, "bad_stage2": {},
    }
    if requests_path is None or not requests_path.exists():
        return state
    # an attempt followed by another attempt of the same call is not that call's final result
    last: Dict[Any, Dict[str, Any]] = {}
    with open(requests_path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec.get("stage") == "stage1_rationale":
                if rec.get("slot_id") is None:  # skip the copies propagated to E/F/G
                    last[("1", str(rec["rationale_id"]))] = rec
            elif rec.get("stage") == "stage2_test":
                last[("2", str(rec["slot_id"]))] = rec
    for (stage, key), rec in last.items():
        if not rec.get("error"):
            state[f"ok_stage{stage}"][key] = rec if stage == "1" else str(rec["prompt_hash"])
        elif rec.get("error_class") == "response":
            state[f"bad_stage{stage}"][key] = str(rec["error"])
    return state


def append_request_records(requests_path: Path, records: List[Dict[str, Any]]) -> None:
    requests_path.parent.mkdir(parents=True, exist_ok=True)
    with open(requests_path, "a", encoding="utf-8", newline="\n") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def run_p0(
    *,
    plan_path: Path,
    inputs_path: Path,
    out_root: Path,
    dry_run: bool = False,
    live: bool = False,
    model: Optional[str] = None,
    pair_filter: Optional[str] = None,
    limit: Optional[int] = None,
    resume: bool = False,
    temperature: float = P0_DEFAULT_TEMPERATURE,
    thinking_level: Optional[str] = P0_DEFAULT_THINKING_LEVEL,
    min_interval_s: float = 0.0,
    stage1_max_tokens: int = P0_STAGE_MAX_OUTPUT_TOKENS["stage1_rationale"],
    stage2_max_tokens: int = P0_STAGE_MAX_OUTPUT_TOKENS["stage2_test"],
    timeout: int = P0_DEFAULT_TIMEOUT_S,
    max_attempts: int = P0_DEFAULT_MAX_ATTEMPTS,
    prompts_dir: Path = PROMPTS_P0_DIR,
    mock_responder: Optional[Any] = None,
    client_factory: Optional[Any] = None,
    sleep_fn: Any = time.sleep,
) -> Dict[str, Any]:
    """Execute the P0 generation plan in 'order' and return summary statistics."""
    if dry_run == live:
        raise ValueError("Specify exactly one of dry_run=True or live=True.")
    if limit is not None and limit < 1:
        raise ValueError("--limit must be >= 1")

    if live:
        effective_model = resolve_p0_live_model(model)
        if client_factory is None and not get_api_key():
            raise ValueError(
                "GEMINI_API_KEY (or GOOGLE_API_KEY) is not set or is empty. "
                "Live mode requires an API key and will not fall back to mock."
            )
    else:
        effective_model = (model or P0_DRY_RUN_REFERENCE_MODEL).strip()

    resolved_out_root = resolve_out_root(out_root, dry_run=dry_run)
    resolved_out_root.mkdir(parents=True, exist_ok=True)
    requests_path = resolved_out_root / "requests.jsonl"

    plan_rows = load_p0_plan(plan_path)
    inputs_by_id = load_p0_inputs(inputs_path)
    verify_plan_and_inputs(plan_rows, inputs_by_id)

    check_run_config(
        resolved_out_root,
        {
            "mode": "dry_run" if dry_run else "live",
            "model": effective_model,
            "temperature": temperature,
            "thinking_level": thinking_level,
            "stage1_max_tokens": stage1_max_tokens,
            "stage2_max_tokens": stage2_max_tokens,
            "timeout_s": timeout,
            "max_attempts": max_attempts,
            "backoff_s": list(P0_DEFAULT_BACKOFF_SCHEDULE),
            "min_interval_s": min_interval_s,
            "sha256_lf": {
                "plan": _file_hash(plan_path),
                "inputs": _file_hash(inputs_path),
                **{
                    name: _file_hash(prompts_dir / f"{name}.txt")
                    for name in ("test_base", "rationale", "anti_smell")
                },
                "p0_arms.py": _file_hash(SRC_DIR / "p0_arms.py"),
                "pipeline_2stage.py": _file_hash(SRC_DIR / "pipeline_2stage.py"),
            },
            "created_at": utc_now_iso(),
            "environment": _environment(),
        },
        resume=resume,
        dry_run=dry_run,
    )

    rationale_slots: Dict[str, List[str]] = defaultdict(list)
    for row in plan_rows:
        if row["arm"] in RATIONALE_ARMS and row.get("rationale_id"):
            rationale_slots[str(row["rationale_id"])].append(str(row["slot_id"]))

    if pair_filter:
        if pair_filter not in inputs_by_id:
            raise ValueError(f"Pair {pair_filter!r} not found in {inputs_path}")
        selected_rows = [r for r in plan_rows if r["pair"] == pair_filter]
    else:
        selected_rows = list(plan_rows)

    if limit is not None:
        selected_rows = selected_rows[:limit]

    state = load_resume_state(requests_path if resume else None)
    consecutive_transient = 0
    rationale_cache: Dict[str, str] = {}
    failed_rationales: Dict[str, str] = {}

    prompt_lengths_by_arm: Dict[str, List[int]] = {arm: [] for arm in ALLOWED_ARMS}
    stage1_prompt_lengths: List[int] = []
    stats: Dict[str, Any] = {
        "mode": "dry_run" if dry_run else "live",
        "model": effective_model,
        "out_root": str(resolved_out_root),
        "total_plan_slots": len(plan_rows),
        "selected_slots": len(selected_rows),
        "generated": 0,
        "skipped_resume": 0,
        "skipped_response_failure": 0,
        "aborted": None,
        "failed": 0,
        "stage1_calls": 0,
        "stage1_reused": 0,
        "stage1_failed": 0,
        "prompt_lengths_by_arm": prompt_lengths_by_arm,
        "stage1_prompt_lengths": stage1_prompt_lengths,
    }

    pacer = make_pacer(min_interval_s, sleep_fn) if min_interval_s > 0 else None

    def should_abort(result: Dict[str, Any], where: str) -> bool:
        """Update the failure streak and decide whether continuing would only waste slots."""
        nonlocal consecutive_transient
        cls = result["error_class"]
        if cls == "transient":
            consecutive_transient += 1
        else:
            consecutive_transient = 0
        if cls in ABORT_CLASSES or consecutive_transient >= MAX_CONSECUTIVE_TRANSIENT_FAILURES:
            stats["aborted"] = f"{cls} at {where}: {result['error']}"
            return True
        return False

    def call(prompt: str, stage: str, max_tokens: int, entry: str) -> Dict[str, Any]:
        return call_llm_p0(
            prompt,
            stage=stage,
            model=effective_model,
            temperature=temperature,
            max_output_tokens=max_tokens,
            thinking_level=thinking_level,
            timeout=timeout,
            max_attempts=max_attempts,
            mock=dry_run,
            entry_function=entry,
            mock_responder=mock_responder,
            client_factory=client_factory,
            sleep_fn=sleep_fn,
            before_request=pacer,
        )

    for slot in selected_rows:
        slot_id = str(slot["slot_id"])
        run_num = int(slot["run"])
        pair_id = str(slot["pair"])
        arm = str(slot["arm"])
        rationale_id = slot.get("rationale_id")
        pair_input = inputs_by_id[pair_id]

        if slot_id in state["bad_stage2"]:
            stats["skipped_response_failure"] += 1
            continue

        rationale_text: Optional[str] = None
        if arm in RATIONALE_ARMS:
            assert rationale_id is not None
            rid = str(rationale_id)
            if rid in state["bad_stage1"]:
                stats["skipped_response_failure"] += 1
                continue
            if rid in failed_rationales:
                stats["failed"] += 1
                continue

            if rid in rationale_cache:
                rationale_text = rationale_cache[rid]
                stats["stage1_reused"] += 1
            else:
                s1_prompt = render_stage1_prompt(pair_input, prompts_dir=prompts_dir)
                s1_hash = sha256_text(s1_prompt)
                stage1_prompt_lengths.append(len(s1_prompt))
                rationale_file = resolved_out_root / "rationales" / f"{rid}.md"
                done = state["ok_stage1"].get(rid)

                if done is not None:
                    # E/F/G must share one rationale: never replace one that may already be in use.
                    if (
                        done["prompt_hash"] != s1_hash
                        or not rationale_file.is_file()
                        or sha256_text(rationale_file.read_text(encoding="utf-8")) != done["response_hash"]
                    ):
                        raise ValueError(
                            f"{rationale_file} is missing or differs from the logged Stage 1 response. "
                            "Restore it from logs/rationales/ before --resume."
                        )
                    rationale_text = rationale_file.read_text(encoding="utf-8")
                    rationale_cache[rid] = rationale_text
                    stats["stage1_reused"] += 1
                else:
                    s1_log_dir = resolved_out_root / "logs" / "rationales" / rid
                    _write(s1_log_dir / "stage1_prompt.txt", s1_prompt)

                    stats["stage1_calls"] += 1
                    s1_res = call(s1_prompt, "stage1_rationale", stage1_max_tokens, pair_input["entry"])
                    if s1_res["text"]:
                        _write(s1_log_dir / "stage1_response.txt", s1_res["text"])
                    if s1_res["ok"]:
                        _write(rationale_file, s1_res["text"])
                    append_request_records(
                        requests_path,
                        [{"slot_id": None, "rationale_id": rid, **att} for att in s1_res["attempts"]],
                    )
                    stop = should_abort(s1_res, f"Stage 1 {rid}")

                    if s1_res["ok"]:
                        rationale_text = s1_res["text"]
                        rationale_cache[rid] = rationale_text
                    else:
                        stats["stage1_failed"] += 1
                        stats["failed"] += 1
                        err_msg = f"stage1_rationale_failed ({rid}): {s1_res['error']}"
                        failed_rationales[rid] = err_msg
                        _write(s1_log_dir / "stage1_error.txt", err_msg + "\n")
                        # copies for p0_eval.py; tokens and time stay on the real attempts only
                        propagated = [
                            {
                                **s1_res["attempts"][-1],
                                "slot_id": affected_slot_id,
                                "rationale_id": rid,
                                "elapsed_ms": 0,
                                "response_hash": None,
                                "input_tokens": None,
                                "output_tokens": None,
                                "thoughts_tokens": None,
                                "error": err_msg,
                                "propagated": True,
                            }
                            for affected_slot_id in rationale_slots[rid]
                        ]
                        append_request_records(requests_path, propagated)
                        if stop:
                            break
                        continue

        rationale_hash = sha256_text(rationale_text) if rationale_text is not None else None
        try:
            s2_prompt = render_stage2_prompt(
                arm=arm,
                pair_input=pair_input,
                rationale=rationale_text,
                prompts_dir=prompts_dir,
            )
        except SignatureExtractionError as exc:
            stats["failed"] += 1
            append_request_records(
                requests_path,
                [
                    {
                        "slot_id": slot_id,
                        "rationale_id": rationale_id,
                        "rationale_hash": rationale_hash,
                        "stage": "stage2_test",
                        "attempt": 0,
                        "model": effective_model,
                        "started_at": utc_now_iso(),
                        "elapsed_ms": 0,
                        "prompt_hash": None,
                        "response_hash": None,
                        "input_tokens": None,
                        "output_tokens": None,
                        "thoughts_tokens": None,
                        "model_version": None,
                        "finish_reason": None,
                        "error": f"SignatureExtractionError: {exc}",
                        "error_class": "input",
                    }
                ],
            )
            continue

        s2_hash = sha256_text(s2_prompt)
        prompt_lengths_by_arm[arm].append(len(s2_prompt))
        test_file = (
            resolved_out_root
            / "generated_tests"
            / f"run{run_num}"
            / arm
            / pair_id
            / "test_generated.py"
        )

        if resume:
            if state["ok_stage2"].get(slot_id) == s2_hash and test_file.is_file():
                stats["skipped_resume"] += 1
                continue
            if test_file.is_file():
                raise FileExistsError(
                    f"Refusing to overwrite existing {test_file} during --resume "
                    "(missing matching slot_id + prompt_hash success record in requests.jsonl)."
                )

        slot_log_dir = resolved_out_root / "logs" / slot_id
        _write(slot_log_dir / "stage2_prompt.txt", s2_prompt)

        s2_res = call(s2_prompt, "stage2_test", stage2_max_tokens, pair_input["entry"])
        if s2_res["text"]:
            _write(slot_log_dir / "stage2_response.txt", s2_res["text"])

        extracted_code: Optional[str] = None
        if s2_res["ok"]:
            try:
                extracted_code = extract_code_block(s2_res["text"], strict=True)
            except ValueError as exc:
                failure = {"error": f"CodeBlockError: {exc}", "error_class": "response"}
                s2_res.update(ok=False, **failure)
                s2_res["attempts"][-1].update(failure)

        append_request_records(
            requests_path,
            [
                {
                    "slot_id": slot_id,
                    "rationale_id": rationale_id,
                    "rationale_hash": rationale_hash,
                    **att,
                }
                for att in s2_res["attempts"]
            ],
        )

        if s2_res["ok"] and extracted_code is not None:
            _write(test_file, extracted_code + "\n")
            stats["generated"] += 1
        else:
            stats["failed"] += 1
        if should_abort(s2_res, f"slot {slot_id}"):
            break

    return stats


def _print_summary(stats: Dict[str, Any]) -> None:
    print(f"P0 Run Summary (mode={stats['mode']}, model={stats['model']})")
    print(f"  out_root       : {stats['out_root']}")
    print(f"  plan slots     : {stats['total_plan_slots']}")
    print(f"  selected slots : {stats['selected_slots']}")
    print(
        f"  generated={stats['generated']} skipped_resume={stats['skipped_resume']} "
        f"failed={stats['failed']} skipped_response_failure={stats['skipped_response_failure']}"
    )
    print(
        f"  stage1_calls={stats['stage1_calls']} stage1_reused={stats['stage1_reused']} "
        f"stage1_failed={stats['stage1_failed']}"
    )
    s1_lens = stats["stage1_prompt_lengths"]
    if s1_lens:
        print(
            f"  Stage 1 prompt chars: n={len(s1_lens)} min={min(s1_lens)} "
            f"mean={sum(s1_lens)/len(s1_lens):.1f} max={max(s1_lens)}"
        )
    print("  Stage 2 prompt chars by arm:")
    for arm in ALLOWED_ARMS:
        lens = stats["prompt_lengths_by_arm"][arm]
        if lens:
            print(
                f"    Arm {arm}: n={len(lens):2d} min={min(lens):4d} "
                f"mean={sum(lens)/len(lens):6.1f} max={max(lens):4d}"
            )
        else:
            print(f"    Arm {arm}: n= 0")


def main() -> None:
    # Windows consoles may default to a legacy code page
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Run TV4 P0 test-generation pipeline")
    ap.add_argument("--plan", type=Path, default=Path("experiments/p0/plan.jsonl"))
    ap.add_argument(
        "--inputs",
        type=Path,
        default=Path("experiments/p0/extraction/llm_inputs.jsonl"),
    )
    ap.add_argument("--out-root", type=Path, default=Path("experiments/p0"))
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="Offline dry-run into _dry_run/")
    mode.add_argument("--live", action="store_true", help="Call live Gemini API")
    ap.add_argument("--model", type=str, default=None, help="Explicit Gemini model ID")
    ap.add_argument("--pair", type=str, default=None, help="Filter to a single pair ID")
    ap.add_argument("--limit", type=int, default=None, help="Max slots to run")
    ap.add_argument("--resume", action="store_true", help="Skip completed slots by slot_id + prompt_hash")
    ap.add_argument("--temperature", type=float, default=P0_DEFAULT_TEMPERATURE)
    ap.add_argument(
        "--thinking-level",
        choices=("minimal", "low", "medium", "high", "none"),
        default=P0_DEFAULT_THINKING_LEVEL,
        help="'none' omits the setting, for models without thinking levels",
    )
    ap.add_argument(
        "--min-interval",
        type=float,
        default=DEFAULT_MIN_INTERVAL_S,
        help="seconds between request starts in live mode (0 disables pacing)",
    )
    ap.add_argument(
        "--stage1-max-tokens",
        type=int,
        default=P0_STAGE_MAX_OUTPUT_TOKENS["stage1_rationale"],
    )
    ap.add_argument(
        "--stage2-max-tokens",
        type=int,
        default=P0_STAGE_MAX_OUTPUT_TOKENS["stage2_test"],
    )
    ap.add_argument("--timeout", type=int, default=P0_DEFAULT_TIMEOUT_S)
    ap.add_argument("--max-attempts", type=int, default=P0_DEFAULT_MAX_ATTEMPTS)
    args = ap.parse_args()

    try:
        stats = run_p0(
            plan_path=args.plan,
            inputs_path=args.inputs,
            out_root=args.out_root,
            dry_run=args.dry_run,
            live=args.live,
            model=args.model,
            pair_filter=args.pair,
            limit=args.limit,
            resume=args.resume,
            temperature=args.temperature,
            min_interval_s=args.min_interval,
            thinking_level=None if args.thinking_level == "none" else args.thinking_level,
            stage1_max_tokens=args.stage1_max_tokens,
            stage2_max_tokens=args.stage2_max_tokens,
            timeout=args.timeout,
            max_attempts=args.max_attempts,
        )
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    _print_summary(stats)
    if stats["aborted"]:
        print(
            f"STOPPED: {stats['aborted']}\n"
            "Remaining slots were not attempted. Fix the cause, then rerun with --resume.",
            file=sys.stderr,
        )
        sys.exit(3)
    if stats["failed"] > 0:
        sys.exit(2)


if __name__ == "__main__":
    main()
