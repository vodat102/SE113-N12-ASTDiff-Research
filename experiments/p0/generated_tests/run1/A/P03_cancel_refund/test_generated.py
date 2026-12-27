from decimal import Decimal
from target import calc_refund


def test_calc_refund_full_refund_boundary():
    deposit_paid = Decimal("1000.0")
    hours_left = 24
    expected_refund = 1000

    actual_refund = calc_refund(deposit_paid, hours_left)

    assert actual_refund == expected_refund, f"Expected {expected_refund} for boundary hours_left={hours_left}, got {actual_refund}"


def test_calc_refund_half_refund_stable():
    deposit_paid = Decimal("1000.0")
    hours_left = 18
    expected_refund = 500

    actual_refund = calc_refund(deposit_paid, hours_left)

    assert actual_refund == expected_refund, f"Expected {expected_refund} for stable hours_left={hours_left}, got {actual_refund}"


def test_calc_refund_zero_refund_boundary():
    deposit_paid = Decimal("1000.0")
    hours_left = 11
    expected_refund = 0

    actual_refund = calc_refund(deposit_paid, hours_left)

    assert actual_refund == expected_refund, f"Expected {expected_refund} for boundary hours_left={hours_left}, got {actual_refund}"
