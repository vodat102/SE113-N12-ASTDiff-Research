from decimal import Decimal
from target import calc_refund


def test_calc_refund_generous_tier_changed_behavior():
    """Verify that cancellations between 12 and 24 hours now return a 50% refund (new behavior)."""
    deposit = Decimal("1000000")
    hours = 15
    expected_refund = Decimal("500000")
    
    actual_refund = calc_refund(deposit, hours)
    
    assert actual_refund == expected_refund, f"Expected refund of {expected_refund}, but got {actual_refund}"


def test_calc_refund_early_cancellation_unchanged_behavior():
    """Verify that cancellations with 24 or more hours left still receive a 100% refund (unchanged behavior)."""
    deposit = Decimal("1000000")
    hours = 24
    expected_refund = Decimal("1000000")
    
    actual_refund = calc_refund(deposit, hours)
    
    assert actual_refund == expected_refund, f"Expected refund of {expected_refund}, but got {actual_refund}"
