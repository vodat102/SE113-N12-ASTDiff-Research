"""Comprehensive tests for P0 TV4 arms, prompt rendering, rationale sharing, and runner."""
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

TV4_DIR = Path(__file__).resolve().parents[1]
WORK_DIR = TV4_DIR.parent
TV4_SRC = TV4_DIR / "src"
TV3_SRC = WORK_DIR / "tv3_astdiff" / "src"

for _p in (str(TV4_DIR), str(TV4_SRC), str(TV3_SRC)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import llm_client  # noqa: E402
import p0_arms  # noqa: E402
import p0_eval  # noqa: E402
import run_p0  # noqa: E402

REAL_PLAN_PATH = WORK_DIR / "experiments" / "p0" / "plan.jsonl"
REAL_INPUTS_PATH = WORK_DIR / "experiments" / "p0" / "extraction" / "llm_inputs.jsonl"


def _sample_pair_input():
    return {
        "id": "P99_demo_pair",
        "entry": "compute_fee",
        "before_code": (
            "def helper(x):\n"
            "    # body-only marker BEFORE_ONLY_TOKEN\n"
            "    return {'val': x * 10}\n\n"
            "def compute_fee(x):\n"
            "    return helper(x)['val']\n"
        ),
        "after_code": (
            "def helper(x):\n"
            "    \"\"\"Helper docstring with {braces} inside.\"\"\"\n"
            "    # body-only marker AFTER_ONLY_TOKEN\n"
            "    return {'val': x * 20}\n\n"
            "def compute_fee(x):\n"
            "    \"\"\"Compute fee {entry} {context}.\"\"\"\n"
            "    return helper(x)['val']\n"
        ),
        "line_diff": (
            "--- before.py\n+++ after.py\n@@ -1,4 +1,5 @@\n"
            "-    return {'val': x * 10}\n+    return {'val': x * 20}\n"
        ),
        "delta_ast": (
            "# scope: 1/2 function(s) affected, 1 edit(s)\n"
            "[MODIFIED Return] after:L4\n"
            "    - return {'val': x * 10}\n"
            "    + return {'val': x * 20}\n"
        ),
    }


def test_real_plan_and_inputs_match_100_percent():
    plan_rows = p0_arms.load_p0_plan(REAL_PLAN_PATH)
    inputs_by_id = p0_arms.load_p0_inputs(REAL_INPUTS_PATH)
    p0_arms.verify_plan_and_inputs(plan_rows, inputs_by_id)

    assert len(plan_rows) == 315
    assert len({r["slot_id"] for r in plan_rows}) == 315

    rationale_ids = {r["rationale_id"] for r in plan_rows if r["rationale_id"] is not None}
    assert len(rationale_ids) == 45
    assert all(r["rationale_id"] is None for r in plan_rows if r["arm"] in ("A", "B", "C", "D"))
    assert all(r["rationale_id"] is not None for r in plan_rows if r["arm"] in ("E", "F", "G"))
    assert len(inputs_by_id) == 15
    assert {r["pair"] for r in plan_rows} == set(inputs_by_id.keys())


def test_whitelist_blocks_forbidden_fields_and_metadata_leak():
    raw_with_forbidden = {
        **_sample_pair_input(),
        "meta": "FORBIDDEN_META_PAYLOAD",
        "probe": "FORBIDDEN_PROBE_TABLE",
        "probes": [{"input": 1}],
        "br": "BR-999-SECRET",
        "answer": "FORBIDDEN_ORACLE",
    }
    clean = p0_arms.sanitize_pair_input(raw_with_forbidden)
    assert set(clean.keys()) == set(p0_arms.ALLOWED_INPUT_KEYS)

    s1 = p0_arms.render_stage1_prompt(raw_with_forbidden)
    for forbidden in (
        "FORBIDDEN_META_PAYLOAD",
        "FORBIDDEN_PROBE_TABLE",
        "BR-999-SECRET",
        "FORBIDDEN_ORACLE",
        "r1-P99",
        "slot_id",
        "rationale_id",
    ):
        assert forbidden not in s1

    sample_rationale = "Intent: change multiplier from 10 to 20."
    for arm in p0_arms.ALLOWED_ARMS:
        p = p0_arms.render_stage2_prompt(
            arm=arm,
            pair_input=raw_with_forbidden,
            rationale=sample_rationale if arm in p0_arms.RATIONALE_ARMS else None,
        )
        for forbidden in (
            "FORBIDDEN_META_PAYLOAD",
            "FORBIDDEN_PROBE_TABLE",
            "BR-999-SECRET",
            "FORBIDDEN_ORACLE",
            f"Arm {arm}",
            "r1-P99",
            "slot_id",
        ):
            assert forbidden not in p


def test_arm_contrasts_b_vs_d_c_vs_b_f_vs_g():
    pair_input = _sample_pair_input()
    anti_smell = p0_arms.load_p0_prompt_templates()["anti_smell"]
    rationale = "Inferred intent: multiplier changed from 10 to 20."

    prompt_a = p0_arms.render_stage2_prompt("A", pair_input)
    prompt_b = p0_arms.render_stage2_prompt("B", pair_input)
    prompt_c = p0_arms.render_stage2_prompt("C", pair_input)
    prompt_d = p0_arms.render_stage2_prompt("D", pair_input)
    prompt_f = p0_arms.render_stage2_prompt("F", pair_input, rationale=rationale)
    prompt_g = p0_arms.render_stage2_prompt("G", pair_input, rationale=rationale)

    # A has After only (no Before, no diff, no delta_ast)
    assert "AFTER_ONLY_TOKEN" in prompt_a
    assert "BEFORE_ONLY_TOKEN" not in prompt_a
    assert "Syntactic Change Slice" not in prompt_a
    assert "Unified Diff" not in prompt_a

    # B vs D differs ONLY by the ΔAST block
    delta_block = f"\n\n### Syntactic Change Slice (ΔAST)\n{pair_input['delta_ast'].rstrip()}"
    assert delta_block in prompt_d
    assert delta_block not in prompt_b
    assert prompt_d.replace(delta_block, "") == prompt_b

    # C vs B differs ONLY by the Unified Diff block and contains NO ΔAST
    diff_block = f"\n\n### Unified Diff\n```diff\n{pair_input['line_diff'].rstrip()}\n```"
    assert diff_block in prompt_c
    assert "ΔAST" not in prompt_c
    assert "Syntactic Change Slice" not in prompt_c
    assert prompt_c.replace(diff_block, "") == prompt_b

    # F vs G differs ONLY by the anti_smell block
    assert anti_smell in prompt_f
    assert anti_smell not in prompt_g
    assert prompt_f.replace(anti_smell, "").strip() == prompt_g.strip()


def test_f_and_g_omit_bodies_and_block_parse_fallback():
    pair_input = _sample_pair_input()
    rationale = "Inferred intent: multiplier changed."
    for arm in ("F", "G"):
        prompt = p0_arms.render_stage2_prompt(arm, pair_input, rationale=rationale)
        assert "BEFORE_ONLY_TOKEN" not in prompt
        assert "AFTER_ONLY_TOKEN" not in prompt
        assert "def helper(x):" in prompt
        assert "Helper docstring with {braces} inside." in prompt

    broken_pair = {**_sample_pair_input(), "after_code": "def broken(:\n    pass\n"}
    with pytest.raises(p0_arms.SignatureExtractionError):
        p0_arms.extract_p0_signatures_and_docstrings(broken_pair["after_code"])
    with pytest.raises(p0_arms.SignatureExtractionError):
        p0_arms.render_stage2_prompt("F", broken_pair, rationale=rationale)

    no_defs_pair = {**_sample_pair_input(), "after_code": "X = 42\n"}
    with pytest.raises(p0_arms.SignatureExtractionError):
        p0_arms.render_stage2_prompt("G", no_defs_pair, rationale=rationale)


def test_braces_in_code_docstring_and_rationale_do_not_break_format():
    pair_input = _sample_pair_input()
    rationale_with_braces = "Dict literal {'a': 1, 'b': {entry}} and {context} and {rules}."
    s1 = p0_arms.render_stage1_prompt(pair_input)
    assert "{braces}" in s1
    for arm in p0_arms.ALLOWED_ARMS:
        s2 = p0_arms.render_stage2_prompt(
            arm,
            pair_input,
            rationale=rationale_with_braces if arm in p0_arms.RATIONALE_ARMS else None,
        )
        assert isinstance(s2, str) and len(s2) > 50


def _write_mini_fixture(tmp_path: Path, arms=("G", "F", "E", "A")):
    pair_input = _sample_pair_input()
    inputs_path = tmp_path / "llm_inputs.jsonl"
    inputs_path.write_text(json.dumps(pair_input) + "\n", encoding="utf-8")

    plan_rows = []
    for idx, arm in enumerate(arms, start=1):
        rid = "r1-P99" if arm in ("E", "F", "G") else None
        plan_rows.append(
            {
                "order": idx,
                "slot_id": f"r1-P99-{arm}",
                "run": 1,
                "pair": "P99_demo_pair",
                "arm": arm,
                "rationale_id": rid,
                "requested_cases": 3,
            }
        )
    plan_path = tmp_path / "plan.jsonl"
    plan_path.write_text(
        "".join(json.dumps(r) + "\n" for r in plan_rows),
        encoding="utf-8",
    )
    return plan_path, inputs_path


@pytest.mark.parametrize("order_arms", [("E", "F", "G"), ("F", "G", "E"), ("G", "E", "F")])
def test_stage1_called_once_per_run_pair_regardless_of_order(tmp_path, order_arms):
    plan_path, inputs_path = _write_mini_fixture(tmp_path, arms=order_arms)
    out_root = tmp_path / "out"
    calls = []

    def responder(prompt, stage):
        calls.append(stage)
        if stage == "stage1_rationale":
            return "Shared rationale text for P99."
        return "```python\nfrom target import compute_fee\n\ndef test_one():\n    assert compute_fee(1) == 20\n```"

    stats = run_p0.run_p0(
        plan_path=plan_path,
        inputs_path=inputs_path,
        out_root=out_root,
        dry_run=True,
        mock_responder=responder,
    )
    assert stats["generated"] == 3
    assert stats["stage1_calls"] == 1
    assert stats["stage1_reused"] == 2
    assert calls.count("stage1_rationale") == 1
    assert calls.count("stage2_test") == 3

    dry_root = out_root / "_dry_run"
    assert (dry_root / "rationales" / "r1-P99.md").read_text(encoding="utf-8") == "Shared rationale text for P99."
    for arm in order_arms:
        s2_prompt = (dry_root / "logs" / f"r1-P99-{arm}" / "stage2_prompt.txt").read_text(encoding="utf-8")
        assert "Shared rationale text for P99." in s2_prompt


def test_stage1_failure_marks_all_three_efg_slots_for_p0_eval(tmp_path, monkeypatch):
    plan_path, inputs_path = _write_mini_fixture(tmp_path, arms=("F", "A", "E", "G"))
    out_root = tmp_path / "live_sim"

    monkeypatch.setenv("GEMINI_API_KEY", "test-placeholder-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test-model")

    class FailingModels:
        def generate_content(self, model, contents, config):
            if "Review the change for" in contents:
                raise RuntimeError("503 UNAVAILABLE")
            return SimpleNamespace(
                text="```python\nfrom target import compute_fee\n\ndef test_ok():\n    assert True\n```",
                usage_metadata=SimpleNamespace(prompt_token_count=10, candidates_token_count=5),
            )

    class FakeClient:
        def __init__(self, api_key, timeout):
            self.models = FailingModels()

    stats = run_p0.run_p0(
        plan_path=plan_path,
        inputs_path=inputs_path,
        out_root=out_root,
        live=True,
        max_attempts=2,
        client_factory=FakeClient,
        sleep_fn=lambda _: None,
    )
    assert stats["stage1_failed"] == 1
    assert stats["generated"] == 1  # Arm A succeeded

    req_path = out_root / "requests.jsonl"
    failed = p0_eval.load_failed_generations(str(req_path))
    assert failed == {"r1-P99-E", "r1-P99-F", "r1-P99-G"}


def test_resume_does_not_overwrite_existing_tests_and_live_requires_model(tmp_path, monkeypatch):
    plan_path, inputs_path = _write_mini_fixture(tmp_path, arms=("A", "B"))
    out_root = tmp_path / "out"

    # --live without model and GEMINI_MODEL must fail cleanly
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(ValueError, match="GEMINI_MODEL"):
        run_p0.run_p0(
            plan_path=plan_path,
            inputs_path=inputs_path,
            out_root=out_root,
            live=True,
        )

    # First dry-run with limit=1 (writes A only)
    stats1 = run_p0.run_p0(
        plan_path=plan_path,
        inputs_path=inputs_path,
        out_root=out_root,
        dry_run=True,
        limit=1,
    )
    assert stats1["generated"] == 1
    dry_root = out_root / "_dry_run"
    test_a = dry_root / "generated_tests" / "run1" / "A" / "P99_demo_pair" / "test_generated.py"
    sentinel_text = test_a.read_text(encoding="utf-8") + "# SENTINEL_DO_NOT_OVERWRITE\n"
    test_a.write_text(sentinel_text, encoding="utf-8")

    # Resume should skip A without overwriting it, and generate B
    stats2 = run_p0.run_p0(
        plan_path=plan_path,
        inputs_path=inputs_path,
        out_root=out_root,
        dry_run=True,
        resume=True,
    )
    assert stats2["skipped_resume"] == 1
    assert stats2["generated"] == 1
    assert test_a.read_text(encoding="utf-8") == sentinel_text
    assert (dry_root / "generated_tests" / "run1" / "B" / "P99_demo_pair" / "test_generated.py").is_file()


def test_dry_run_only_writes_to_dry_run_dir_and_matches_p0_eval_paths(tmp_path):
    plan_path, inputs_path = _write_mini_fixture(tmp_path, arms=("A", "F"))
    out_root = tmp_path / "p0_root"

    run_p0.run_p0(
        plan_path=plan_path,
        inputs_path=inputs_path,
        out_root=out_root,
        dry_run=True,
    )

    assert not (out_root / "generated_tests").exists()
    assert not (out_root / "requests.jsonl").exists()
    dry_root = out_root / "_dry_run"
    assert (dry_root / "generated_tests" / "run1" / "A" / "P99_demo_pair" / "test_generated.py").is_file()
    assert (dry_root / "generated_tests" / "run1" / "F" / "P99_demo_pair" / "test_generated.py").is_file()
    assert (dry_root / "logs" / "r1-P99-A" / "stage2_prompt.txt").is_file()
    assert (dry_root / "requests.jsonl").is_file()


def test_missing_code_block_records_error_and_does_not_write_test(tmp_path):
    plan_path, inputs_path = _write_mini_fixture(tmp_path, arms=("A",))
    out_root = tmp_path / "out"

    stats = run_p0.run_p0(
        plan_path=plan_path,
        inputs_path=inputs_path,
        out_root=out_root,
        dry_run=True,
        mock_responder=lambda prompt, stage: "Here is prose without any code block.",
    )
    assert stats["generated"] == 0
    assert stats["failed"] == 1
    dry_root = out_root / "_dry_run"
    assert not (dry_root / "generated_tests" / "run1" / "A" / "P99_demo_pair" / "test_generated.py").exists()
    assert p0_eval.load_failed_generations(str(dry_root / "requests.jsonl")) == {"r1-P99-A"}


def test_cli_live_rejects_missing_model(tmp_path, monkeypatch):
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    plan_path, inputs_path = _write_mini_fixture(tmp_path, arms=("A",))
    proc = subprocess.run(
        [
            sys.executable,
            str(TV4_DIR / "run_p0.py"),
            "--plan",
            str(plan_path),
            "--inputs",
            str(inputs_path),
            "--out-root",
            str(tmp_path / "out"),
            "--live",
        ],
        capture_output=True,
        text=True,
    )
    assert proc.returncode != 0
    assert "GEMINI_MODEL" in proc.stderr


def test_pilot_backward_compatibility():
    # Pilot extract_code_block without strict=True preserves raw fallback
    assert llm_client.extract_code_block("assert True") == "assert True"
    assert llm_client.PILOT_DEFAULT_MODEL == "gemini-3.8-flash"


# --- behaviours required before the design freeze ---------------------------------------------


def _live(tmp_path, fn, *, arms=("A",), out="live", **kwargs):
    """Run live mode against a fake client; fn(prompt) returns a response or raises."""
    plan_path, inputs_path = _write_mini_fixture(tmp_path, arms=arms)
    slept = []

    class FakeClient:
        def __init__(self, api_key, timeout):
            self.models = SimpleNamespace(generate_content=lambda model, contents, config: fn(contents))

    kwargs.setdefault("model", "gemini-test-model")
    stats = run_p0.run_p0(
        plan_path=plan_path,
        inputs_path=inputs_path,
        out_root=tmp_path / out,
        live=True,
        client_factory=FakeClient,
        sleep_fn=slept.append,
        **kwargs,
    )
    return stats, tmp_path / out, slept


def _response(text, finish="STOP"):
    return SimpleNamespace(
        text=text,
        model_version="gemini-test-model-001",
        candidates=[SimpleNamespace(finish_reason=SimpleNamespace(name=finish))],
        usage_metadata=SimpleNamespace(
            prompt_token_count=11, candidates_token_count=7, thoughts_token_count=3
        ),
    )


def _good(prompt):
    if "Review the change for" in prompt:
        return _response("Rationale line one.\r\nLine two.")
    return _response("```python\nfrom target import compute_fee\n\ndef test_ok():\n    assert compute_fee(1) == 20\n```")


def _records(out):
    return [json.loads(x) for x in (out / "requests.jsonl").read_text(encoding="utf-8").splitlines()]


@pytest.fixture
def api_key(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-placeholder-key")


def test_real_prompts_never_contain_pair_id_or_change_hint():
    inputs = p0_arms.load_p0_inputs(REAL_INPUTS_PATH)
    for pid, pair in inputs.items():
        prompts = [p0_arms.render_stage1_prompt(pair)]
        prompts += [p0_arms.render_stage2_prompt(a, pair, rationale="R.") for a in p0_arms.ALLOWED_ARMS]
        for prompt in prompts:
            assert pid not in prompt
            assert "If a change is described" not in prompt
    leaking = {**_sample_pair_input(), "delta_ast": "### ΔAST P99_demo_pair\n[MODIFIED Return]"}
    with pytest.raises(ValueError, match="leaks into prompt"):
        p0_arms.sanitize_pair_input(leaking)


def test_all_arms_except_g_carry_the_same_anti_smell_block():
    rules = p0_arms.load_p0_prompt_templates()["anti_smell"]
    for arm in p0_arms.ALLOWED_ARMS:
        prompt = p0_arms.render_stage2_prompt(arm, _sample_pair_input(), rationale="R.")
        assert (rules in prompt) == (arm != "G")


def test_live_without_resume_never_overwrites(tmp_path, api_key):
    _, out, _ = _live(tmp_path, _good)
    before = {p: p.read_bytes() for p in out.rglob("*") if p.is_file()}
    with pytest.raises(FileExistsError, match="Nothing was overwritten"):
        _live(tmp_path, _good)
    assert {p: p.read_bytes() for p in out.rglob("*") if p.is_file()} == before


@pytest.mark.parametrize(
    "changed", [{"model": "other-model"}, {"temperature": 0.9}, {"thinking_level": "high"}, {"stage2_max_tokens": 99}]
)
def test_resume_rejects_a_different_configuration(tmp_path, api_key, changed):
    _live(tmp_path, _good)
    with pytest.raises(ValueError, match="different configuration"):
        _live(tmp_path, _good, resume=True, **changed)
    stats, _, _ = _live(tmp_path, _good, resume=True)
    assert stats["skipped_resume"] == 1


@pytest.mark.parametrize("bad", [_response("no code here"), _response("```python\nx = 1\n```", "MAX_TOKENS")])
def test_unusable_response_is_final_and_not_resampled(tmp_path, api_key, bad):
    stats, out, slept = _live(tmp_path, lambda p: bad)
    assert (stats["failed"], slept, len(_records(out))) == (1, [], 1)
    calls = []
    stats, out, _ = _live(tmp_path, lambda p: calls.append(p) or _good(p), resume=True)
    assert calls == [] and stats["skipped_response_failure"] == 1
    assert p0_eval.load_failed_generations(str(out / "requests.jsonl")) == {"r1-P99-A"}


def test_truncated_rationale_is_not_passed_to_efg(tmp_path, api_key):
    def fn(prompt):
        return _response("Half a ration", "MAX_TOKENS") if "Review the change for" in prompt else _good(prompt)

    stats, out, _ = _live(tmp_path, fn, arms=("E", "F", "G", "A"))
    assert (stats["generated"], stats["stage1_failed"]) == (1, 1)
    assert not (out / "rationales").exists()
    assert p0_eval.load_failed_generations(str(out / "requests.jsonl")) == {f"r1-P99-{a}" for a in "EFG"}
    stats, _, _ = _live(tmp_path, _good, arms=("E", "F", "G", "A"), resume=True)
    assert (stats["skipped_response_failure"], stats["stage1_calls"]) == (3, 0)


def test_transient_failure_is_retried_then_recovered_by_resume(tmp_path, api_key):
    def down(prompt):
        raise RuntimeError("503 UNAVAILABLE")

    stats, out, slept = _live(tmp_path, down)
    assert (stats["failed"], stats["aborted"], slept) == (1, None, [5, 15, 30])
    stats, out, _ = _live(tmp_path, _good, resume=True)
    assert stats["generated"] == 1
    assert p0_eval.load_failed_generations(str(out / "requests.jsonl")) == set()


@pytest.mark.parametrize(
    "message, expected_calls",
    [
        ("429 RESOURCE_EXHAUSTED quotaId: GenerateRequestsPerDayPerProjectPerModel-FreeTier", 1),
        ("429 RESOURCE_EXHAUSTED requests per minute", 4),
        ("400 INVALID_ARGUMENT: api key not valid (internal ref 1500)", None),
        ("503 UNAVAILABLE", 12),
    ],
)
def test_run_stops_instead_of_failing_every_remaining_slot(tmp_path, api_key, message, expected_calls):
    class ApiError(Exception):
        code = int(message[:3])

    calls = []

    def fn(prompt):
        calls.append(prompt)
        raise ApiError(message)

    stats, out, _ = _live(tmp_path, fn, arms=("A", "B", "C", "D"))
    assert stats["aborted"]
    assert len(calls) == (expected_calls or 1)
    stats, _, _ = _live(tmp_path, _good, arms=("A", "B", "C", "D"), resume=True)
    assert stats["generated"] == 4


def test_telemetry_and_shared_rationale_hash(tmp_path, api_key):
    _, out, _ = _live(tmp_path, _good, arms=("G", "E", "F"))
    records = _records(out)
    for rec in records:
        assert rec["model_version"] == "gemini-test-model-001"
        assert (rec["finish_reason"], rec["thoughts_tokens"]) == ("STOP", 3)
    s1 = next(r for r in records if r["stage"] == "stage1_rationale")
    assert {r["rationale_hash"] for r in records if r["stage"] == "stage2_test"} == {s1["response_hash"]}
    assert llm_client.sha256_text((out / "rationales" / "r1-P99.md").read_text(encoding="utf-8")) == s1["response_hash"]
    config = json.loads((out / "run_config.json").read_text(encoding="utf-8"))
    assert config["thinking_level"] == "minimal" and "test-placeholder-key" not in json.dumps(config)


def test_resume_refuses_to_replace_a_rationale_already_in_use(tmp_path, api_key):
    arms = ("E", "F", "G")
    _, out, _ = _live(tmp_path, _good, arms=arms, limit=1)
    (out / "rationales" / "r1-P99.md").write_text("edited", encoding="utf-8")
    with pytest.raises(ValueError, match="Restore it"):
        _live(tmp_path, _good, arms=arms, resume=True)


def test_request_summary_counts_calls_retries_tokens_and_cost(tmp_path, api_key):
    from summarize_requests import summarize

    failures = iter([RuntimeError("503 UNAVAILABLE")])

    def fn(prompt):
        for exc in failures:
            raise exc
        return _good(prompt)

    _, out, _ = _live(tmp_path, fn, arms=("A", "E", "F"))
    got = summarize(out / "requests.jsonl", price_in=1.0, price_out=2.0)["groups"]
    assert list(got) == ["stage1", "A", "E", "F", "total"]
    assert (got["A"]["calls"], got["A"]["retries"], got["A"]["calls_without_tokens"]) == (2, 1, 1)
    total = got["total"]
    assert (total["calls"], total["retries"], total["failed_calls"]) == (5, 1, 1)
    assert (total["input_tokens"], total["output_tokens"], total["thoughts_tokens"]) == (44, 28, 12)
    assert total["cost_usd"] == round((44 * 1.0 + 40 * 2.0) / 1e6, 4)


def test_request_summary_ignores_propagated_failures(tmp_path, api_key):
    from summarize_requests import summarize

    stats, out, _ = _live(tmp_path, lambda p: _response("cut", "MAX_TOKENS"), arms=("E", "F", "G"))
    assert stats["stage1_failed"] == 1
    assert summarize(out / "requests.jsonl")["groups"]["total"]["calls"] == 1


def test_pacer_spaces_request_starts():
    now, slept = [100.0], []

    def sleep(seconds):
        slept.append(round(seconds, 3))
        now[0] += seconds

    wait = run_p0.make_pacer(4.5, sleep, clock=lambda: now[0])
    wait()
    now[0] += 1.0  # the request took 1 s
    wait()
    now[0] += 6.0  # slower than the interval: no extra wait
    wait()
    assert slept == [3.5]


def test_pacing_covers_every_attempt_and_may_change_on_resume(tmp_path, api_key):
    calls = []

    def fn(prompt):
        calls.append(prompt)
        if len(calls) == 1:
            raise RuntimeError("503 UNAVAILABLE")
        return _good(prompt)

    stats, _, slept = _live(tmp_path, fn, arms=("A", "B"), limit=1, min_interval_s=4.5)
    assert stats["generated"] == 1
    assert len(slept) == 2 and 5 in slept  # one back-off, one pacing wait before the second attempt
    stats, _, _ = _live(tmp_path, _good, arms=("A", "B"), resume=True, min_interval_s=0)
    assert (stats["skipped_resume"], stats["generated"]) == (1, 1)
