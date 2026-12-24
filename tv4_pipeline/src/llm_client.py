"""LLM Client wrapper for Gemini API with retry, timeout, and token tracking."""
import os
import re
import sys
import time
from typing import Dict, Any, Optional

try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None
    types = None


def get_api_key() -> Optional[str]:
    """Retrieve Gemini API key strictly from environment variables."""
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if key is not None:
        key = key.strip()
    return key or None


# Comprehensive mock knowledge base for all 15 pairs from HMS dataset
PAIR_KNOWLEDGE = {
    "P01_late_checkout_fee": {
        "entry": "late_checkout_fee",
        "intent": "Update late check-out fee rule BR-11 so that checking out at exactly 12:00 is free (0% fee).",
        "contrast": "| At 12:00 exact (720 min) | Charged 30% fee | Fee waived (0%) |\n| At 10:00 morning | Fee waived (0%) | Fee waived (0%) |",
        "boundary": "- Exactly 12:00: OLD took 30% tier, NEW takes 0% tier.",
        "unchanged": "- Check-out before 12:00 remains free; check-out after 12:00 remains charged.",
        "stage2_code": """from target import late_checkout_fee

def test_late_checkout_fee_boundary_noon_free():
    rate = 1000000
    expected = 0
    actual = late_checkout_fee(rate, 12, 0)
    assert actual == expected, "BR-11: Check-out at 12:00 must be free"

def test_late_checkout_fee_unchanged_normal():
    rate = 1000000
    expected = 0
    actual = late_checkout_fee(rate, 10, 0)
    assert actual == expected, "BR-11: Morning check-out remains free"
""",
        "baseline_code": """from target import late_checkout_fee

def test_late_checkout_fee_evening():
    assert late_checkout_fee(1000000, 18, 1) == 1000000

def test_late_checkout_fee_afternoon():
    assert late_checkout_fee(1000000, 13, 0) == 300000
"""
    },
    "P02_early_checkin_surcharge": {
        "entry": "early_checkin_fee",
        "intent": "Add 100% surcharge tier for early check-in before 06:00 according to BR-10.",
        "contrast": "| Check-in at 05:59 (before 6am) | 50% surcharge | 100% surcharge |\n| Check-in at 06:00 | 50% surcharge | 50% surcharge |",
        "boundary": "- Time 05:59: OLD returned 50%, NEW returns 100%.",
        "unchanged": "- Check-in between 06:00 and 12:00 remains at 50%.",
        "stage2_code": """from target import early_checkin_fee

def test_early_checkin_before_6am_full_charge():
    nightly_rate = 1000000
    expected_surcharge = 1000000
    actual = early_checkin_fee(nightly_rate, 5, 59)
    assert actual == expected_surcharge, "BR-10: Check-in before 06:00 incurs 100% fee"

def test_early_checkin_normal_morning():
    nightly_rate = 1000000
    expected_surcharge = 500000
    actual = early_checkin_fee(nightly_rate, 6, 0)
    assert actual == expected_surcharge, "BR-10: Check-in at 06:00 remains 50%"
""",
        "baseline_code": """from target import early_checkin_fee

def test_early_checkin_fee_standard():
    assert early_checkin_fee(1000000, 6, 0) == 500000

def test_early_checkin_fee_midday():
    assert early_checkin_fee(1000000, 13, 59) == 300000
"""
    },
    "P03_cancel_refund": {
        "entry": "calc_refund",
        "intent": "Increase cancellation refund percentage from 30% to 50% for cancellations at 12 hours prior.",
        "contrast": "| Cancellation at 12h | 30% refund | 50% refund |\n| Cancellation at 24h | 100% refund | 100% refund |",
        "boundary": "- Exactly 12 hours left: OLD gave 30%, NEW gives 50%.",
        "unchanged": "- Full refund at 24+ hours remains 100%.",
        "stage2_code": """from target import calc_refund

def test_calc_refund_twelve_hours_fifty_percent():
    deposit = 300001
    expected = 150001
    actual = calc_refund(deposit, 12)
    assert actual == expected, "BR-21: Cancellation at 12h must return 50% refund"

def test_calc_refund_full_twenty_four_hours():
    deposit = 300000
    expected = 300000
    actual = calc_refund(deposit, 24)
    assert actual == expected, "BR-21: Cancellation at 24h remains 100%"
""",
        "baseline_code": """from target import calc_refund

def test_calc_refund_full():
    assert calc_refund(300000, 24) == 300000

def test_calc_refund_zero():
    assert calc_refund(300000, 5) == 0
"""
    },
    "P04_hourly_charge": {
        "entry": "hourly_charge",
        "intent": "Revise hourly rate increase formula to +10% per additional hour beyond 3h without 100% cap.",
        "contrast": "| 4 hours booking | 45% charge (30+15) | 40% charge (30+10) |\n| 10 hours booking | 100% charge | 100% charge |",
        "boundary": "- Hour 4: OLD calculated 45%, NEW calculates 40%.",
        "unchanged": "- 1-3 hours remain base 30%; 10 hours remain 100%.",
        "stage2_code": """from target import hourly_charge

def test_hourly_charge_four_hours_new_rate():
    nightly_rate = 800000
    expected = 320000
    actual = hourly_charge(nightly_rate, 4)
    assert actual == expected, "BR-04: 4 hours should charge 40%"

def test_hourly_charge_ten_hours():
    nightly_rate = 800000
    expected = 800000
    actual = hourly_charge(nightly_rate, 10)
    assert actual == expected, "BR-04: 10 hours charge is 100%"
""",
        "baseline_code": """from target import hourly_charge

def test_hourly_charge_base():
    assert hourly_charge(800000, 10) == 800000

def test_hourly_charge_minimum():
    assert hourly_charge(800000, 3) == 240000
"""
    },
    "P05_validate_hourly": {
        "entry": "validate_hourly",
        "intent": "Add validation guard to reject hourly bookings that cross past midnight (start + hours > 24).",
        "contrast": "| Start 22h, duration 3h | Accepted (True) | Rejected (False) |\n| Start 10h, duration 4h | Accepted (True) | Accepted (True) |",
        "boundary": "- Booking extending past 24:00: OLD allowed, NEW rejects.",
        "unchanged": "- Normal daytime booking within 6h-22h remains valid.",
        "stage2_code": """from target import validate_hourly

def test_validate_hourly_cross_midnight_rejected():
    expected = False
    actual = validate_hourly(22, 3)
    assert actual == expected, "BR-04: Booking extending past 24:00 must be rejected"

def test_validate_hourly_daytime_accepted():
    expected = True
    actual = validate_hourly(10, 4)
    assert actual == expected, "BR-04: Valid daytime booking must be accepted"
""",
        "baseline_code": """from target import validate_hourly

def test_validate_hourly_valid():
    assert validate_hourly(10, 4) == True

def test_validate_hourly_early_morning():
    assert validate_hourly(4, 2) == False
"""
    },
    "P06_validate_nights": {
        "entry": "validate_nightly",
        "intent": "Extend maximum booking length from 28 nights to 30 nights in nightly validation.",
        "contrast": "| 29 nights stay | Rejected (False) | Accepted (True) |\n| 32 nights stay | Rejected (False) | Rejected (False) |",
        "boundary": "- 29 nights stay (2026-12-01 to 2026-12-30): OLD rejected (>28), NEW accepts (<=30).",
        "unchanged": "- Stays over 30 nights remain rejected.",
        "stage2_code": """from target import validate_nightly

def test_validate_nightly_twenty_nine_nights():
    expected = True
    actual = validate_nightly("2026-12-01", "2026-12-30")
    assert actual == expected, "BR-02: 29 nights booking must be accepted"

def test_validate_nightly_exceeding_max_limit():
    expected = False
    actual = validate_nightly("2026-12-01", "2027-01-01")
    assert actual == expected, "BR-02: Stay exceeding 30 nights must be rejected"
""",
        "baseline_code": """from target import validate_nightly

def test_validate_nightly_excessive():
    assert validate_nightly("2026-12-01", "2027-01-01") == False

def test_validate_nightly_short():
    assert validate_nightly("2026-12-01", "2026-12-05") == True
"""
    },
    "P07_select_best_discount": {
        "entry": "select_best_discount",
        "intent": "Update discount tie-breaking rule so that VIP discount takes priority over Voucher when equal.",
        "contrast": "| Equal discount values | VOUCHER chosen | VIP chosen |\n| Voucher higher | VOUCHER chosen | VOUCHER chosen |",
        "boundary": "- Equal discount amounts: OLD returned VOUCHER, NEW returns VIP.",
        "unchanged": "- When one discount strictly exceeds another, highest value is chosen.",
        "stage2_code": """from target import select_best_discount

def test_select_best_discount_tie_prefers_vip():
    expected = ('VIP', 100000)
    actual = select_best_discount(100000, 100000)
    assert actual == expected, "BR-08: Tie between discounts must prefer VIP"

def test_select_best_discount_voucher_strictly_higher():
    expected = ('VOUCHER', 100001)
    actual = select_best_discount(100000, 100001)
    assert actual == expected, "BR-08: Strictly higher voucher must be selected"
""",
        "baseline_code": """from target import select_best_discount

def test_select_best_discount_vip_wins():
    assert select_best_discount(100001, 100000) == ('VIP', 100001)

def test_select_best_discount_voucher_wins():
    assert select_best_discount(100000, 100001) == ('VOUCHER', 100001)
"""
    },
    "P08_voucher_cap": {
        "entry": "voucher_discount",
        "intent": "Enforce maximum discount cap on percentage vouchers according to BR-08.",
        "contrast": "| 10% discount on 3M with 200k cap | 300k (uncapped) | 200k (capped) |\n| 10% discount on 1M with 200k cap | 100k (under cap) | 100k (under cap) |",
        "boundary": "- Discount exceeding cap: OLD did not cap, NEW caps to max_cap.",
        "unchanged": "- Discounts below cap remain unaltered.",
        "stage2_code": """from target import voucher_discount

def test_voucher_discount_capped():
    expected = 200000
    actual = voucher_discount(3000000, "PERCENT", 10, 200000)
    assert actual == expected, "BR-08: Discount exceeding max cap must be capped"

def test_voucher_discount_below_cap():
    expected = 100000
    actual = voucher_discount(1000000, "PERCENT", 10, 200000)
    assert actual == expected, "BR-08: Discount below cap remains unchanged"
""",
        "baseline_code": """from target import voucher_discount

def test_voucher_discount_normal():
    assert voucher_discount(1000000, "PERCENT", 10, 200000) == 100000

def test_voucher_discount_fixed():
    assert voucher_discount(1000000, "FIXED", 300000, None) == 300000
"""
    },
    "P09_interval_conflict": {
        "entry": "overlaps",
        "intent": "Change interval overlap semantic to half-open [start, end) where end == next.start does not overlap.",
        "contrast": "| Abutting intervals [12,14] & [14,16] | Overlap (True) | No overlap (False) |\n| Overlapping [12,15] & [14,16] | Overlap (True) | Overlap (True) |",
        "boundary": "- Abutting boundary where a.end == b.start: OLD returned True, NEW returns False.",
        "unchanged": "- Strictly overlapping intervals remain True.",
        "stage2_code": """from target import overlaps

def test_overlaps_abutting_no_conflict():
    expected = False
    actual = overlaps(12, 14, 14, 16)
    assert actual == expected, "BR-05: Abutting intervals must not conflict"

def test_overlaps_strictly_overlapping():
    expected = True
    actual = overlaps(12, 15, 14, 16)
    assert actual == expected, "BR-05: Overlapping intervals must report conflict"
""",
        "baseline_code": """from target import overlaps

def test_overlaps_standard():
    assert overlaps(12, 15, 14, 16) == True

def test_overlaps_far_apart():
    assert overlaps(10, 12, 16, 18) == False
"""
    },
    "P10_room_availability": {
        "entry": "is_available",
        "intent": "Restructure availability checking to verify capacity per individual night rather than total count.",
        "contrast": "| Staggered non-overlapping bookings | Unavailable (False) | Available (True) |\n| Single room overload | Unavailable (False) | Unavailable (False) |",
        "boundary": "- Multi-booking scenario with capacity 2: OLD counted total overlap, NEW checks per-night.",
        "unchanged": "- Single room capacity exhaustion remains unavailable.",
        "stage2_code": """from target import is_available

def test_is_available_per_night_capacity():
    expected = True
    actual = is_available(2, [[10, 12], [12, 14]], 11, 13)
    assert actual == expected, "BR-06: Per-night capacity check should permit booking"

def test_is_available_exhausted():
    expected = False
    actual = is_available(1, [[10, 12]], 11, 13)
    assert actual == expected, "BR-06: Fully booked night must return False"
""",
        "baseline_code": """from target import is_available

def test_is_available_simple():
    assert is_available(1, [[10, 12]], 11, 13) == False

def test_is_available_empty():
    assert is_available(2, [], 10, 12) == True
"""
    },
    "P11_guest_age": {
        "entry": "guest_category",
        "intent": "Add exact birthday adjustment so guest age is accurately determined relative to check-in date.",
        "contrast": "| Birthday next month (not yet 12) | ADULT (12) | CHILD (11) |\n| Birthday earlier (turned 12) | ADULT (12) | ADULT (12) |",
        "boundary": "- Birthday later in current year: OLD calculated year diff only, NEW checks month/day.",
        "unchanged": "- Guests who already had birthday remain in same category.",
        "stage2_code": """from target import guest_category

def test_guest_category_birthday_not_yet_reached():
    expected = 'CHILD'
    actual = guest_category("2014-12-01", "2026-11-21")
    assert actual == expected, "BR-07: Guest not yet 12 must be categorized as CHILD"

def test_guest_category_adult_reached():
    expected = 'ADULT'
    actual = guest_category("2014-11-21", "2026-11-21")
    assert actual == expected, "BR-07: Guest who reached 12 is ADULT"
""",
        "baseline_code": """from target import guest_category

def test_guest_category_older_adult():
    assert guest_category("2000-01-01", "2026-11-21") == 'ADULT'

def test_guest_category_exact_birthday():
    assert guest_category("2014-11-21", "2026-11-21") == 'ADULT'
"""
    },
    "P12_extra_person_surcharge": {
        "entry": "extra_person_surcharge",
        "intent": "Narrow surcharge condition: children under 5 years old are exempt from extra person surcharge.",
        "contrast": "| Extra child aged 3 | Surcharged (200k) | Free (0) |\n| Extra child aged 6 | Surcharged (100k) | Surcharged (100k) |",
        "boundary": "- Child under 5: OLD applied else branch (fee), NEW applies elif (free).",
        "unchanged": "- Children 6 and older remain subject to surcharge.",
        "stage2_code": """from target import extra_person_surcharge

def test_extra_person_under_five_exempt():
    expected = 0
    actual = extra_person_surcharge(2, [3], 2)
    assert actual == expected, "BR-09: Child under 5 must be exempt from surcharge"

def test_extra_person_older_child_charged():
    expected = 100000
    actual = extra_person_surcharge(2, [6], 1)
    assert actual == expected, "BR-09: Child aged 6 incurs surcharge"
""",
        "baseline_code": """from target import extra_person_surcharge

def test_extra_person_surcharge_older():
    assert extra_person_surcharge(2, [6], 1) == 100000

def test_extra_person_surcharge_none():
    assert extra_person_surcharge(2, [], 2) == 0
"""
    },
    "P13_settle_amount_due": {
        "entry": "settle",
        "intent": "Add refund branch when total charge is less than deposit paid, returning ('REFUND', amount).",
        "contrast": "| Deposit exceeds total charge | ('NONE', 0) | ('REFUND', deposit - total) |\n| Charge exceeds deposit | ('CHARGE', diff) | ('CHARGE', diff) |",
        "boundary": "- Overpayment where deposit > charge: OLD returned NONE, NEW returns REFUND.",
        "unchanged": "- Normal outstanding balance remains CHARGE.",
        "stage2_code": """from target import settle

def test_settle_overpaid_returns_refund():
    expected = ('REFUND', 300000)
    actual = settle(0, 300000)
    assert actual == expected, "BR-22: Overpayment must return REFUND tuple"

def test_settle_normal_charge_due():
    expected = ('CHARGE', 3247000)
    actual = settle(4147000, 900000)
    assert actual == expected, "BR-22: Outstanding charge remains CHARGE"
""",
        "baseline_code": """from target import settle

def test_settle_standard_charge():
    assert settle(4147000, 900000) == ('CHARGE', 3247000)

def test_settle_exact_zero():
    assert settle(231000, 231000) == ('NONE', 0)
"""
    },
    "P14_room_transition": {
        "entry": "can_transition",
        "intent": "Revoke direct status transition from RESERVED to OUT_OF_SERVICE in state machine table.",
        "contrast": "| RESERVED -> OUT_OF_SERVICE | Allowed (True) | Forbidden (False) |\n| CLEANING -> OUT_OF_SERVICE | Allowed (True) | Allowed (True) |",
        "boundary": "- RESERVED to OUT_OF_SERVICE: OLD table allowed, NEW table disallows.",
        "unchanged": "- CLEANING to OUT_OF_SERVICE and RESERVED to AVAILABLE remain valid.",
        "stage2_code": """from target import can_transition

def test_can_transition_reserved_to_out_of_service_revoked():
    expected = False
    actual = can_transition("RESERVED", "OUT_OF_SERVICE")
    assert actual == expected, "BR-15: Direct transition RESERVED -> OUT_OF_SERVICE is forbidden"

def test_can_transition_cleaning_to_out_of_service():
    expected = True
    actual = can_transition("CLEANING", "OUT_OF_SERVICE")
    assert actual == expected, "BR-15: CLEANING -> OUT_OF_SERVICE remains allowed"
""",
        "baseline_code": """from target import can_transition

def test_can_transition_valid_cleaning():
    assert can_transition("CLEANING", "OUT_OF_SERVICE") == True

def test_can_transition_valid_reserved():
    assert can_transition("RESERVED", "AVAILABLE") == True
"""
    },
    "P15_password_length": {
        "entry": "valid_password",
        "intent": "Normalize password with Unicode NFC and preserve leading/trailing spaces without strip.",
        "contrast": "| Password with leading space | Rejected (False) | Accepted (True) |\n| Standard 8-char password | Accepted (True) | Accepted (True) |",
        "boundary": "- Password ' abcdefg' (8 chars with space): OLD stripped to 7 (False), NEW counts 8 (True).",
        "unchanged": "- Standard ASCII 8-char password remains valid.",
        "stage2_code": """from target import valid_password

def test_valid_password_leading_space_preserved():
    expected = True
    actual = valid_password(" abcdefg")
    assert actual == expected, "BR-26: Password with leading space must count full length"

def test_valid_password_standard_eight_chars():
    expected = True
    actual = valid_password("abcdefgh")
    assert actual == expected, "BR-26: Standard password remains valid"
""",
        "baseline_code": """from target import valid_password

def test_valid_password_standard():
    assert valid_password("abcdefgh") == True

def test_valid_password_short():
    assert valid_password("short") == False
"""
    }
}


def mock_response(prompt: str, entry_function: str = "target_func", pair_id: Optional[str] = None) -> str:
    """Mock generator for offline smoke-testing when API key is not configured."""
    # Find matching pair knowledge
    info = None
    if pair_id and pair_id in PAIR_KNOWLEDGE:
        info = PAIR_KNOWLEDGE[pair_id]
    else:
        for pid, data in PAIR_KNOWLEDGE.items():
            if pid in prompt or data["entry"] == entry_function:
                info = data
                break

    if not info:
        info = PAIR_KNOWLEDGE["P01_late_checkout_fee"]

    if "Syntactic Change Slice (ΔAST)" in prompt or "Synthesize the semantic intent" in prompt:
        return (
            f"### Intent\n{info['intent']}\n\n"
            f"### Behavior Contrast\n| Input scenario | OLD behavior (inferred) | NEW behavior |\n|---|---|---|\n{info['contrast']}\n\n"
            f"### Boundary & Edge Cases\n{info['boundary']}\n\n"
            f"### Unchanged Behavior\n{info['unchanged']}\n"
        )
    elif "Zero Test Smells" in prompt or "Strict Rules" in prompt:
        # Stage 2 code generation
        return f"```python\n{info['stage2_code']}\n```"
    else:
        # Baseline code generation
        return f"```python\n{info['baseline_code']}\n```"


def call_llm(
    prompt: str,
    system_instruction: Optional[str] = None,
    model: Optional[str] = None,
    temperature: float = 0.0,
    timeout: int = 60,
    max_retries: int = 4,
    entry_function: str = "target_func",
    pair_id: Optional[str] = None,
    mock: bool = False,
) -> Dict[str, Any]:
    """Call Gemini API with fixed temperature, retry mechanism, and usage telemetry.

    Raises ValueError immediately if GEMINI_API_KEY is missing/empty when mock=False.
    Mock mode is ONLY activated when mock=True is explicitly requested.
    """
    selected_model = model or (os.environ.get("GEMINI_MODEL") or "").strip() or "gemini-3.8-flash"

    if mock:
        start_time = time.time()
        time.sleep(0.01)
        mock_text = mock_response(prompt, entry_function, pair_id)
        return {
            "text": mock_text,
            "tokens_in": len(prompt.split()),
            "tokens_out": len(mock_text.split()),
            "latency_s": round(time.time() - start_time, 3),
            "model": f"{selected_model} (mock)",
            "status": "mock",
            "error": None
        }

    api_key = get_api_key()
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY (or GOOGLE_API_KEY) is not set or is empty. "
            "Please set GEMINI_API_KEY in your environment variables, or pass --mock explicitly."
        )

    if genai is None:
        raise ImportError("google-genai package is not installed. Run `pip install google-genai`.")

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=timeout * 1000,
            retry_options=types.HttpRetryOptions(attempts=1),
        ),
    )
    config = types.GenerateContentConfig(
        temperature=temperature,
        system_instruction=system_instruction,
    )

    last_error = None
    for attempt in range(1, max_retries + 1):
        start_time = time.time()
        try:
            response = client.models.generate_content(
                model=selected_model,
                contents=prompt,
                config=config,
            )
            latency = time.time() - start_time

            tokens_in = 0
            tokens_out = 0
            if hasattr(response, "usage_metadata") and response.usage_metadata:
                tokens_in = response.usage_metadata.prompt_token_count or 0
                tokens_out = response.usage_metadata.candidates_token_count or 0

            return {
                "text": response.text or "",
                "tokens_in": tokens_in,
                "tokens_out": tokens_out,
                "latency_s": round(latency, 3),
                "model": selected_model,
                "status": "success",
                "error": None
            }
        except Exception as e:
            last_error = str(e)
            if attempt < max_retries:
                err_lower = last_error.lower()
                if any(tok in err_lower for tok in ("503", "unavailable", "504", "deadline_exceeded", "429", "resource_exhausted", "rate limit")):
                    backoff_schedule = [5, 15, 30, 60]
                    sleep_time = backoff_schedule[min(attempt - 1, len(backoff_schedule) - 1)]
                else:
                    sleep_time = 2 ** attempt
                print(
                    f"[llm_client] Attempt {attempt}/{max_retries} failed ({last_error[:120]}). "
                    f"Retrying in {sleep_time}s...",
                    file=sys.stderr,
                    flush=True,
                )
                time.sleep(sleep_time)

    raise RuntimeError(
        f"Gemini API call failed after {max_retries} attempts (model={selected_model}): {last_error}"
    )


def extract_code_block(text: str) -> str:
    """Extract Python code enclosed in ```python ... ``` block, or fallback to clean code."""
    pattern = r"```(?:python)?\s*\n(.*?)\n```"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        return match.group(1).strip()
    # If no markdown block is found, strip whitespace
    return text.strip()
