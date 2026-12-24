import pytest
from target import late_checkout_fee, late_checkout_rate


def test_late_checkout_fee_standard_cases():
    """Test standard late checkout fee calculations with various nightly rates and times."""
    # 500.0 nightly rate
    # <= 12:00 -> 0% fee -> 0
    assert late_checkout_fee(500, 10, 0) == 0
    assert late_checkout_fee(500, 12, 0) == 0

    # 12:01 to 15:00 -> 30% fee -> 500 * 30 // 100 = 150
    assert late_checkout_fee(500, 12, 1) == 150
    assert late_checkout_fee(500, 14, 30) == 150
    assert late_checkout_fee(500, 15, 0) == 150

    # 15:01 to 18:00 -> 50% fee -> 500 * 50 // 100 = 250
    assert late_checkout_fee(500, 15, 1) == 250
    assert late_checkout_fee(500, 17, 45) == 250
    assert late_checkout_fee(500, 18, 0) == 250

    # > 18:00 -> 100% fee -> 500 * 100 // 100 = 500
    assert late_checkout_fee(500, 18, 1) == 500
    assert late_checkout_fee(500, 20, 0) == 500
    assert late_checkout_fee(500, 23, 59) == 500


def test_late_checkout_fee_boundary_times():
    """Test exact boundary hours and minutes."""
    rate = 200

    # Exact 12:00 (0% -> 0)
    assert late_checkout_fee(rate, 12, 0) == 0

    # Exact 12:01 (30% -> 60)
    assert late_checkout_fee(rate, 12, 1) == 60

    # Exact 15:00 (30% -> 60)
    assert late_checkout_fee(rate, 15, 0) == 60

    # Exact 15:01 (50% -> 100)
    assert late_checkout_fee(rate, 15, 1) == 100

    # Exact 18:00 (50% -> 100)
    assert late_checkout_fee(rate, 18, 0) == 100

    # Exact 18:01 (100% -> 200)
    assert late_checkout_fee(rate, 18, 1) == 200


def test_late_checkout_fee_various_nightly_rates():
    """Test behavior with different nightly rates including zero, negative, and float values."""
    # Zero nightly rate
    assert late_checkout_fee(0, 16, 0) == 0

    # Integer division truncation check: 333 * 30 // 100 = 9990 // 100 = 99
    assert late_checkout_fee(333, 13, 0) == 99

    # Floating point nightly rate
    assert late_checkout_fee(150.50, 19, 0) == 150.50


def test_late_checkout_fee_edge_case_hours():
    """Test edge cases for hours (e.g., midnight, early morning, next-day hours)."""
    # Midnight (00:00)
    assert late_checkout_fee(100, 0, 0) == 0

    # Early morning (06:30)
    assert late_checkout_fee(100, 6, 30) == 0

    # Late night / hours past 24 if passed directly
    assert late_checkout_fee(100, 25, 0) == 100
