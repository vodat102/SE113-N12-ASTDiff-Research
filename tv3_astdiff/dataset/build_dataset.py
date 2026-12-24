"""Generate the 15 Before/After evolution pairs (HMS business-rule revisions).

Each pair lives in dataset/pairs/<ID>/ with:
  before.py  - version before the change
  after.py   - version after the change (may also carry non-semantic noise:
               comments, docstrings, formatting, to mimic real commits)
  meta.json  - id, BR reference, change category, entry function, probes

Run:  python3 dataset/build_dataset.py
"""
import json
import os
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pairs")

ROUND = '''from decimal import Decimal, ROUND_HALF_UP


def round_vnd(x):
    """HALF_UP to 1 VND."""
    return int(Decimal(x).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
'''

PAIRS = []


def pair(pid, br, category, entry, desc, noise, probes, before, after):
    PAIRS.append(dict(id=pid, br=br, change_category=category, entry=entry,
                      description=desc, has_cosmetic_noise=noise,
                      probes=probes, before=before, after=after))


# ---------------------------------------------------------------- P01
pair("P01_late_checkout_fee", "BR-11", "ROR (relational operator)",
     "late_checkout_fee",
     "Check-out at exactly 12:00 is no longer charged a late fee (< becomes <=).",
     False, [[1000000, 12, 0], [1000000, 12, 1], [1000000, 18, 1]],
     '''
def late_checkout_rate(hour, minute=0):
    t = hour * 60 + minute
    if t < 12 * 60:
        return 0
    elif t <= 15 * 60:
        return 30
    elif t <= 18 * 60:
        return 50
    return 100


def late_checkout_fee(nightly_rate, hour, minute=0):
    return nightly_rate * late_checkout_rate(hour, minute) // 100
''',
     '''
def late_checkout_rate(hour, minute=0):
    t = hour * 60 + minute
    if t <= 12 * 60:
        return 0
    elif t <= 15 * 60:
        return 30
    elif t <= 18 * 60:
        return 50
    return 100


def late_checkout_fee(nightly_rate, hour, minute=0):
    return nightly_rate * late_checkout_rate(hour, minute) // 100
''')

# ---------------------------------------------------------------- P02
pair("P02_early_checkin_surcharge", "BR-10", "BRANCH_INSERT (new elif tier)",
     "early_checkin_fee",
     "A new 100% tier is added for check-in before 06:00.",
     True, [[1000000, 5, 59], [1000000, 6, 0], [1000000, 13, 59]],
     '''
def early_checkin_rate(hour, minute=0):
    t = hour * 60 + minute
    if t >= 14 * 60:
        return 0
    elif t >= 12 * 60:
        return 30
    else:
        return 50


def early_checkin_fee(nightly_rate, hour, minute=0):
    return nightly_rate * early_checkin_rate(hour, minute) // 100
''',
     '''
def early_checkin_rate(hour, minute=0):
    """Surcharge (percent of one night) for early check-in, BR-10."""
    t = hour * 60 + minute  # minutes since midnight, business timezone
    if t >= 14 * 60:
        return 0
    elif t >= 12 * 60:
        return 30
    elif t >= 6 * 60:
        return 50
    else:
        return 100


def early_checkin_fee(nightly_rate, hour, minute=0):
    return nightly_rate * early_checkin_rate(hour, minute) // 100
''')

# ---------------------------------------------------------------- P03
pair("P03_cancel_refund", "BR-21", "CONST (business constant)",
     "calc_refund",
     "Refund for 12 <= H < 24 changes from 30% to 50% of depositPaid.",
     False, [[300001, 12], [300000, 23.99], [300000, 24]],
     ROUND + '''

def refund_percent(hours_left):
    if hours_left >= 24:
        return 100
    if hours_left >= 12:
        return 30
    return 0


def calc_refund(deposit_paid, hours_left):
    return round_vnd(Decimal(deposit_paid) * refund_percent(hours_left) / 100)
''',
     ROUND + '''

def refund_percent(hours_left):
    if hours_left >= 24:
        return 100
    if hours_left >= 12:
        return 50
    return 0


def calc_refund(deposit_paid, hours_left):
    return round_vnd(Decimal(deposit_paid) * refund_percent(hours_left) / 100)
''')

# ---------------------------------------------------------------- P04
pair("P04_hourly_charge", "BR-04", "ARITH (formula change)",
     "hourly_charge",
     "Hourly ratio grows +10%/hour after hour 3 (was +15% capped at 100).",
     True, [[800000, 4], [800000, 5], [800000, 10]],
     ROUND + '''

def hourly_ratio(hours):
    if hours <= 3:
        return 30
    return min(100, 30 + 15 * (hours - 3))


def hourly_charge(nightly_rate, hours):
    return round_vnd(Decimal(nightly_rate) * hourly_ratio(hours) / 100)
''',
     ROUND + '''

def hourly_ratio(hours):
    # 1-3h: 30%; from hour 4: +10% per extra hour (4h=40%, ..., 10h=100%)
    if hours <= 3:
        return 30
    return 30 + 10 * (hours - 3)


def hourly_charge(nightly_rate, hours):
    return round_vnd(Decimal(nightly_rate) * hourly_ratio(hours) / 100)
''')

# ---------------------------------------------------------------- P05
pair("P05_validate_hourly", "BR-04 / BRG-02", "GUARD_INSERT (new validation)",
     "validate_hourly",
     "Hourly booking may not end after 24:00 (no crossing midnight).",
     False, [[22, 3], [22, 2], [21, 3]],
     '''
def validate_hourly(start_hour, hours):
    if start_hour < 6 or start_hour > 22:
        return False
    if hours < 1 or hours > 10:
        return False
    return True
''',
     '''
def validate_hourly(start_hour, hours):
    if start_hour < 6 or start_hour > 22:
        return False
    if hours < 1 or hours > 10:
        return False
    if start_hour + hours > 24:
        return False
    return True
''')

# ---------------------------------------------------------------- P06
pair("P06_validate_nights", "BR-03", "CONST (boundary in condition)",
     "validate_nightly",
     "Maximum stay is raised from 28 to 30 nights.",
     True, [["2026-12-01", "2026-12-30"], ["2026-12-01", "2026-12-31"],
            ["2026-12-01", "2027-01-01"]],
     '''
from datetime import date


def nights_between(check_in, check_out):
    return (date.fromisoformat(check_out) - date.fromisoformat(check_in)).days


def validate_nightly(check_in, check_out):
    nights = nights_between(check_in, check_out)
    if nights < 1 or nights > 28:
        return False
    return True
''',
     '''
from datetime import date


def nights_between(check_in, check_out):
    return (date.fromisoformat(check_out) - date.fromisoformat(check_in)).days


def validate_nightly(check_in, check_out):
    """NIGHTLY stay: 1..30 nights (BR-03)."""
    nights = nights_between(check_in, check_out)
    if nights < 1 or nights > 30:
        return False
    return True
''')

# ---------------------------------------------------------------- P07
pair("P07_select_best_discount", "BR-42", "ROR (tie-break)",
     "select_best_discount",
     "On a tie, VIP discount now wins over the voucher (>= becomes >).",
     False, [[100000, 100000], [100000, 100001], [100001, 100000]],
     '''
def select_best_discount(vip_discount, voucher_discount):
    if voucher_discount >= vip_discount:
        return ("VOUCHER", voucher_discount)
    return ("VIP", vip_discount)
''',
     '''
def select_best_discount(vip_discount, voucher_discount):
    if voucher_discount > vip_discount:
        return ("VOUCHER", voucher_discount)
    return ("VIP", vip_discount)
''')

# ---------------------------------------------------------------- P08
pair("P08_voucher_cap", "BR-40 / BR-43", "STMT_INSERT (cap via maxDiscount)",
     "voucher_discount",
     "PERCENT voucher is now capped by maxDiscount when present.",
     True, [[3000000, "PERCENT", 10, 200000], [1000000, "PERCENT", 10, 200000],
            [1000000, "FIXED", 300000, None]],
     ROUND + '''

def voucher_discount(room_charge, kind, value, max_discount=None):
    if kind == "PERCENT":
        d = round_vnd(Decimal(room_charge) * Decimal(value) / 100)
    else:
        d = value
    return min(d, room_charge)
''',
     ROUND + '''

def voucher_discount(room_charge, kind, value, max_discount=None):
    if kind == "PERCENT":
        d = round_vnd(Decimal(room_charge) * Decimal(value) / 100)
        if max_discount is not None:
            d = min(d, max_discount)
    else:
        d = value
    return min(d, room_charge)  # BR-43: never exceed room charge
''')

# ---------------------------------------------------------------- P09
pair("P09_interval_conflict", "BR-60", "ROR x2 (closed -> half-open interval)",
     "overlaps",
     "Adjacent bookings (end == start) no longer conflict.",
     False, [[12, 14, 14, 16], [12, 15, 14, 16], [10, 12, 8, 10]],
     '''
def overlaps(a_start, a_end, b_start, b_end):
    return a_start <= b_end and b_start <= a_end


def count_conflicts(bookings, start, end):
    return sum(1 for (s, e) in bookings if overlaps(s, e, start, end))
''',
     '''
def overlaps(a_start, a_end, b_start, b_end):
    return a_start < b_end and b_start < a_end


def count_conflicts(bookings, start, end):
    return sum(1 for (s, e) in bookings if overlaps(s, e, start, end))
''')

# ---------------------------------------------------------------- P10
pair("P10_room_availability", "BR-61 / BRG-05", "LOOP_RESTRUCTURE (per-night demand)",
     "is_available",
     "Availability checks demand per night instead of counting all overlapping bookings.",
     True, [[2, [[10, 12], [12, 14]], 11, 13], [1, [[10, 12]], 11, 13],
            [2, [[10, 14], [11, 13]], 12, 13]],
     '''
def is_available(supply, bookings, req_start, req_end):
    overlapping = 0
    for (s, e) in bookings:
        if s < req_end and req_start < e:
            overlapping += 1
    return overlapping + 1 <= supply
''',
     '''
def is_available(supply, bookings, req_start, req_end):
    """True if every night in [req_start, req_end) still has a free unit."""
    for night in range(req_start, req_end):
        demand = 0
        for (s, e) in bookings:
            if s <= night < e:
                demand += 1
        if demand + 1 > supply:
            return False
    return True
''')

# ---------------------------------------------------------------- P11
pair("P11_guest_age", "BR-31", "BRANCH_INSERT (birthday adjustment)",
     "guest_category",
     "Age is computed in completed years at check-in (birthday not reached yet => -1).",
     False, [["2014-12-01", "2026-11-21"], ["2020-11-22", "2026-11-21"],
            ["2014-11-21", "2026-11-21"]],
     '''
from datetime import date


def age_at(dob, check_in):
    b = date.fromisoformat(dob)
    c = date.fromisoformat(check_in)
    return c.year - b.year


def classify(age):
    if age < 6:
        return "INFANT"
    if age < 12:
        return "CHILD"
    return "ADULT"


def guest_category(dob, check_in):
    return classify(age_at(dob, check_in))
''',
     '''
from datetime import date


def age_at(dob, check_in):
    b = date.fromisoformat(dob)
    c = date.fromisoformat(check_in)
    age = c.year - b.year
    if (c.month, c.day) < (b.month, b.day):
        age -= 1
    return age


def classify(age):
    if age < 6:
        return "INFANT"
    if age < 12:
        return "CHILD"
    return "ADULT"


def guest_category(dob, check_in):
    return classify(age_at(dob, check_in))
''')

# ---------------------------------------------------------------- P12
pair("P12_extra_person_surcharge", "BR-30 / BR-31", "ELSE_TO_ELIF (infants free)",
     "extra_person_surcharge",
     "Children under 6 are no longer charged (else becomes elif age >= 6).",
     True, [[2, [3], 2], [2, [6], 1], [1, [12, 4], 1]],
     '''
def extra_person_surcharge(adults, child_ages, nights):
    total_adults = adults
    children = 0
    for age in child_ages:
        if age >= 12:
            total_adults += 1
        else:
            children += 1
    extra_adults = max(0, total_adults - 2)
    return (extra_adults * 200000 + children * 100000) * nights
''',
     '''
def extra_person_surcharge(adults, child_ages, nights):
    total_adults = adults
    children = 0
    for age in child_ages:
        if age >= 12:            # 12+ counts as adult
            total_adults += 1
        elif age >= 6:           # 6-11: 100,000/night; under 6: free
            children += 1
    extra_adults = max(0, total_adults - 2)
    return (extra_adults * 200000 + children * 100000) * nights
''')

# ---------------------------------------------------------------- P13
pair("P13_settle_amount_due", "BR-84", "BRANCH_INSERT (refund branch)",
     "settle",
     "Negative amountDue now triggers a refund instead of no gateway call.",
     False, [[4147000, 900000], [231000, 231000], [0, 300000]],
     '''
def settle(total, deposit_paid):
    amount_due = total - deposit_paid
    if amount_due > 0:
        return ("CHARGE", amount_due)
    return ("NONE", 0)
''',
     '''
def settle(total, deposit_paid):
    amount_due = total - deposit_paid
    if amount_due > 0:
        return ("CHARGE", amount_due)
    elif amount_due < 0:
        return ("REFUND", -amount_due)
    return ("NONE", 0)
''')

# ---------------------------------------------------------------- P14
pair("P14_room_transition", "BR-65 / BR-69 / BRG-04", "DATA (transition table)",
     "can_transition",
     "RESERVED -> OUT_OF_SERVICE is no longer allowed.",
     True, [["RESERVED", "OUT_OF_SERVICE"], ["CLEANING", "OUT_OF_SERVICE"],
            ["RESERVED", "AVAILABLE"]],
     '''
ALLOWED = {
    "AVAILABLE": {"RESERVED", "OCCUPIED", "OUT_OF_SERVICE"},
    "RESERVED": {"AVAILABLE", "OCCUPIED", "OUT_OF_SERVICE"},
    "OCCUPIED": {"CLEANING"},
    "CLEANING": {"AVAILABLE", "OUT_OF_SERVICE"},
    "OUT_OF_SERVICE": {"AVAILABLE"},
}


class IllegalStateTransition(Exception):
    pass


def can_transition(src, dst):
    return dst in ALLOWED.get(src, set())


def transition(src, dst):
    if not can_transition(src, dst):
        raise IllegalStateTransition(f"{src} -> {dst}")
    return dst
''',
     '''
# BR-65: room state machine. RESERVED must be unassigned before maintenance.
ALLOWED = {
    "AVAILABLE": {"RESERVED", "OCCUPIED", "OUT_OF_SERVICE"},
    "RESERVED": {"AVAILABLE", "OCCUPIED"},
    "OCCUPIED": {"CLEANING"},
    "CLEANING": {"AVAILABLE", "OUT_OF_SERVICE"},
    "OUT_OF_SERVICE": {"AVAILABLE"},
}


class IllegalStateTransition(Exception):
    pass


def can_transition(src, dst):
    return dst in ALLOWED.get(src, set())


def transition(src, dst):
    if not can_transition(src, dst):
        raise IllegalStateTransition(f"{src} -> {dst}")
    return dst
''')

# ---------------------------------------------------------------- P15
pair("P15_password_length", "BR-70", "CALL_CHANGE (NFC, no strip)",
     "valid_password",
     "Length counts NFC code points and no longer strips surrounding spaces.",
     False, [[" abcdefg"], ["abcdefgh"], ["é" * 4]],
     '''
def valid_password(password):
    n = len(password.strip())
    return 8 <= n <= 64
''',
     '''
import unicodedata


def valid_password(password):
    n = len(unicodedata.normalize("NFC", password))
    return 8 <= n <= 64
''')


def main():
    os.makedirs(OUT, exist_ok=True)
    for p in PAIRS:
        d = os.path.join(OUT, p["id"])
        os.makedirs(d, exist_ok=True)
        for v in ("before", "after"):
            src = textwrap.dedent(p[v]).lstrip("\n")
            with open(os.path.join(d, f"{v}.py"), "w", encoding="utf-8") as f:
                f.write(src)
        meta = {k: p[k] for k in ("id", "br", "change_category", "entry",
                                  "description", "has_cosmetic_noise", "probes")}
        with open(os.path.join(d, "meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"wrote {len(PAIRS)} pairs to {OUT}")


if __name__ == "__main__":
    main()
