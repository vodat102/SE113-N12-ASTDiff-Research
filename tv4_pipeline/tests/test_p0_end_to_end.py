"""Generation to scoring on real HMS pairs with hand-written responses (protocol section 7).

No API call and no P0 result: the responses below are fixtures that trigger each failure mode.
"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

WORK_DIR = Path(__file__).resolve().parents[2]
for _p in (WORK_DIR / "tv4_pipeline", WORK_DIR / "tv4_pipeline" / "src", WORK_DIR / "tv3_astdiff" / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import drift_eval  # noqa: E402
import p0_eval  # noqa: E402
import run_p0  # noqa: E402

PAIRS = WORK_DIR / "tv3_astdiff" / "dataset" / "pairs"
INPUTS = WORK_DIR / "experiments" / "p0" / "extraction" / "llm_inputs.jsonl"

HIT_P03 = "def test_hit():\n    assert calc_refund(100000, 12) == 50000, 'BR'\n"
HIT_P10 = "def test_hit():\n    assert is_available(2, [(1, 2), (2, 3)], 1, 3), 'per night'\n"

# name: (pair, imported names, test body, outcome, reason or None, any_hit)
CASES = {
    "detect": ("P03_cancel_refund", "calc_refund", HIT_P03, "DETECT", None, 1),
    "broken_with_hit": (
        "P03_cancel_refund", "calc_refund",
        HIT_P03 + "\ndef test_wrong():\n    assert calc_refund(100000, 24) == 50000, 'wrong'\n",
        "BROKEN", None, 1),
    "neutral": (
        "P03_cancel_refund", "calc_refund",
        "def test_same():\n    assert calc_refund(100000, 24) == 100000, 'same'\n", "NEUTRAL", None, 0),
    "wrong_argument_type": (
        "P06_validate_nights", "validate_nightly",
        "from datetime import date\n\ndef test_type():\n"
        "    assert validate_nightly(date(2026, 1, 1), date(2026, 1, 30)), 'date'\n", "BROKEN", None, 0),
    "per_night_capacity": ("P10_room_availability", "is_available", HIT_P10, "DETECT", None, 1),
    "wrong_expectation": (
        "P11_guest_age", "guest_category",
        "def test_six():\n    assert guest_category('2020-01-01', '2026-01-01') == 'ADULT', 'six'\n",
        "BROKEN", None, 0),
    "syntax_error": (
        "P12_extra_person_surcharge", "extra_person_surcharge",
        "def test_comma():\n    assert extra_person_surcharge(2, [7], 1) == 1,200,000\n",
        "OTHER", "collection_error_after", "NA"),
    "import_error": (
        "P11_guest_age", "guest_category, no_such_name",
        "def test_x():\n    assert guest_category('2020-01-01', '2026-01-01')\n",
        "OTHER", "collection_error_after", "NA"),
    "expected_exception_missing_on_before": (
        "P14_room_transition", "transition, IllegalStateTransition",
        "import pytest\n\ndef test_raises():\n    with pytest.raises(IllegalStateTransition):\n"
        "        transition('RESERVED', 'OUT_OF_SERVICE')\n", "DETECT", None, 1),
    "runtime_error_on_before": (
        "P14_room_transition", "can_transition",
        "def test_key():\n    label = {False: 'no'}[can_transition('RESERVED', 'OUT_OF_SERVICE')]\n"
        "    assert label == 'no', 'KeyError on Before'\n", "OTHER", None, 0),
    "timeout": (
        "P03_cancel_refund", "calc_refund",
        "def test_loop():\n    while True:\n        pass\n", "OTHER", "timeout", "NA"),
}


@pytest.mark.parametrize("name", CASES)
def test_generated_suite_is_scored_as_the_protocol_says(name, tmp_path, monkeypatch):
    pair, names, body, outcome, reason, any_hit = CASES[name]
    monkeypatch.setenv("GEMINI_API_KEY", "test-placeholder-key")
    if name == "timeout":
        monkeypatch.setattr(drift_eval, "TIMEOUT", 3)

    record = next(x for x in INPUTS.read_text(encoding="utf-8").splitlines() if json.loads(x)["id"] == pair)
    (tmp_path / "inputs.jsonl").write_text(record + "\n", encoding="utf-8")
    slot = dict(order=1, slot_id="r1-A", run=1, pair=pair, arm="A", rationale_id=None, requested_cases=3)
    (tmp_path / "plan.jsonl").write_text(json.dumps(slot) + "\n", encoding="utf-8")
    text = f"```python\nfrom target import {names}\n\n{body}```"

    class FakeClient:
        def __init__(self, api_key, timeout):
            self.models = SimpleNamespace(
                generate_content=lambda model, contents, config: SimpleNamespace(text=text, usage_metadata=None)
            )

    out = tmp_path / "out"
    stats = run_p0.run_p0(
        plan_path=tmp_path / "plan.jsonl", inputs_path=tmp_path / "inputs.jsonl", out_root=out,
        live=True, model="fixture", client_factory=FakeClient,
    )
    assert stats["generated"] == 1

    failed = p0_eval.load_failed_generations(str(out / "requests.jsonl"))
    row, _ = p0_eval.evaluate_slot(slot, str(out / "generated_tests"), str(PAIRS), failed)
    assert (row["outcome"], row["any_hit"]) == (outcome, any_hit)
    if reason:
        assert row["reason"] == reason
