import pytest
from target import late_checkout_fee, late_checkout_rate


def test_late_checkout_fee_standard_cases():
    """Test standard hourly thresholds for late checkout fees."""
    nightly_rate = 200

    # <= 12:00 (0% rate)
    assert late_checkout_fee(nightly_rate, 10, 0) == 0
    assert late_checkout_fee(nightly_rate, 12, 0) == 0

    # > 12:00 and <= 15:00 (30% rate)
    # 200 * 30 // 100 = 60
    assert late_checkout_fee(nightly_rate, 13, 0) == 60
    assert late_checkout_fee(nightly_rate, 15, 0) == 60

    # > 15:00 and <= 18:00 (50% rate)
    # 200 * 50 // 100 = 100
    assert late_checkout_fee(nightly_rate, 16, 30) == 100
    assert late_checkout_fee(nightly_rate, 18, 0) == 100

    # > 18:00 (100% rate)
    # 200 * 100 // 100 = 200
    assert late_checkout_fee(nightly_rate, 19, 0) == 200
    assert late_checkout_fee(nightly_rate, 23, 59) == 200


def test_late_checkout_fee_boundary_minutes():
    """Test exact minute-level boundaries for late checkouts."""
    nightly_rate = 100

    # Exactly 12:00 -> 0% -> 0
    assert late_checkout_fee(nightly_rate, 12, 0) == 0

    # 12:01 -> 30% -> 30
    assert late_checkout_fee(nightly_rate, 12, 1) == 30

    # Exactly 15:00 -> 30% -> 30
    assert late_checkout_fee(nightly_rate, 15, 0) == 30

    # 15:01 -> 50% -> 50
    assert late_checkout_fee(nightly_rate, 15, 1) == 50

    # Exactly 18:00 -> 50% -> 50
    assert late_checkout_fee(nightly_rate, 18, 0) == 50

    # 18:01 -> 100% -> 100
    assert late_checkout_fee(nightly_rate, 18, 1) == 100


def test_late_checkout_fee_default_minutes():
    """Test that the minute parameter defaults to 0 correctly."""
    nightly_rate = 150

    # 12:00 default minute -> 0
    assert late_checkout_fee(nightly_rate, 12) == 0
    # 15:00 default minute -> 30% of 150 = 45
    assert late_checkout_fee(nightly_rate, 15) == 45
    # 18:00 default minute -> 50% of 150 = 75
    assert late_checkout_fee(nightly_rate, 18) == 75
    # 19:00 default minute -> 100% of 150 = 150
    assert late_checkout_fee(nightly_rate, 19) == 150


def test_late_checkout_fee_various_nightly_rates():
    """Test calculations with different nightly rates, including zero and division/rounding behavior."""
    # Zero nightly rate
    assert late_checkout_fee(0, 16, 0) == 0

    # Non-integer division check (using integer floor division operator //)
    # Nightly rate 99, rate 30% -> 99 * 30 // 100 = 2970 // 100 = 29
    assert late_checkout_fee(99, 13, 0) == 29

    # Nightly rate 250, rate 50% -> 250 * 50 // 100 = 125
    assert late_checkout_fee(250, 17, 0) == 125
