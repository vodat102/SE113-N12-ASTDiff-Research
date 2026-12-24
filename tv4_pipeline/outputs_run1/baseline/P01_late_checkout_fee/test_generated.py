import pytest
from target import late_checkout_fee, late_checkout_rate


def test_late_checkout_fee_standard_rate():
    # Test typical checkout times and fee calculations
    # 12:00 or earlier -> 0% rate -> fee is 0
    assert late_checkout_fee(200, 10, 0) == 0
    assert late_checkout_fee(200, 12, 0) == 0

    # Between 12:01 and 15:00 -> 30% rate
    # 200 * 30 // 100 = 60
    assert late_checkout_fee(200, 13, 30) == 60
    assert late_checkout_fee(200, 15, 0) == 60

    # Between 15:01 and 18:00 -> 50% rate
    # 200 * 50 // 100 = 100
    assert late_checkout_fee(200, 16, 0) == 100
    assert late_checkout_fee(200, 18, 0) == 100

    # After 18:00 -> 100% rate
    # 200 * 100 // 100 = 200
    assert late_checkout_fee(200, 19, 0) == 200
    assert late_checkout_fee(200, 23, 59) == 200


def test_late_checkout_fee_boundary_minutes():
    # Exact boundaries
    # 12:00 -> rate 0 -> fee 0
    assert late_checkout_fee(150, 12, 0) == 0
    # 12:01 -> rate 30 -> 150 * 30 // 100 = 45
    assert late_checkout_fee(150, 12, 1) == 45

    # 15:00 -> rate 30 -> 150 * 30 // 100 = 45
    assert late_checkout_fee(150, 15, 0) == 45
    # 15:01 -> rate 50 -> 150 * 50 // 100 = 75
    assert late_checkout_fee(150, 15, 1) == 75

    # 18:00 -> rate 50 -> 150 * 50 // 100 = 75
    assert late_checkout_fee(150, 18, 0) == 75
    # 18:01 -> rate 100 -> 150 * 100 // 100 = 150
    assert late_checkout_fee(150, 18, 1) == 150


def test_late_checkout_fee_default_minute():
    # Verify that minute defaults to 0 when omitted
    # 12:00 default -> 0
    assert late_checkout_fee(100, 12) == 0
    # 15:00 default -> 30% -> 30
    assert late_checkout_fee(100, 15) == 30
    # 18:00 default -> 50% -> 50
    assert late_checkout_fee(100, 18) == 50
    # 19:00 default -> 100% -> 100
    assert late_checkout_fee(100, 19) == 100


def test_late_checkout_fee_various_nightly_rates():
    nightly_rate = 350
    # 0%
    assert late_checkout_fee(nightly_rate, 10, 0) == 0
    # 30% -> 350 * 30 // 100 = 105
    assert late_checkout_fee(nightly_rate, 14, 0) == 105
    # 50% -> 350 * 50 // 100 = 175
    assert late_checkout_fee(nightly_rate, 17, 30) == 175
    # 100% -> 350
    assert late_checkout_fee(nightly_rate, 21, 0) == 350


def test_late_checkout_fee_zero_and_negative_nightly_rates():
    assert late_checkout_fee(0, 16, 0) == 0
    # Negative rate logic (if applicable in domain)
    assert late_checkout_fee(-100, 16, 0) == -50
