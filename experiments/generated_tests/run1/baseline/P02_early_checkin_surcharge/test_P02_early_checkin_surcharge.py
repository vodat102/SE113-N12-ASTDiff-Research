from target import early_checkin_fee, early_checkin_rate
import pytest


def test_early_checkin_fee_standard_after_14_hours():
    # Check-in at 14:00 or later should have 0% fee (0 surcharge)
    assert early_checkin_fee(100, 14, 0) == 0
    assert early_checkin_fee(250, 15, 30) == 0
    assert early_checkin_fee(100, 23, 59) == 0


def test_early_checkin_fee_boundary_14_hours():
    # Exactly 14:00 is the threshold for 0% surcharge
    assert early_checkin_fee(200, 14, 0) == 0


def test_early_checkin_fee_between_12_and_14_hours():
    # Check-in between 12:00 and 13:59 should have 30% fee
    assert early_checkin_fee(100, 12, 0) == 30
    assert early_checkin_fee(100, 13, 59) == 30
    assert early_checkin_fee(200, 12, 30) == 60


def test_early_checkin_fee_between_6_and_12_hours():
    # Check-in between 06:00 and 11:59 should have 50% fee
    assert early_checkin_fee(100, 6, 0) == 50
    assert early_checkin_fee(100, 11, 59) == 50
    assert early_checkin_fee(300, 9, 15) == 150


def test_early_checkin_fee_before_6_hours():
    # Check-in before 06:00 (00:00 to 05:59) should have 100% fee
    assert early_checkin_fee(100, 0, 0) == 100
    assert early_checkin_fee(100, 5, 59) == 100
    assert early_checkin_fee(150, 3, 30) == 150


def test_early_checkin_fee_default_minute():
    # Test that minute defaults to 0 correctly
    assert early_checkin_fee(100, 14) == 0
    assert early_checkin_fee(100, 13) == 30
    assert early_checkin_fee(100, 11) == 50
    assert early_checkin_fee(100, 5) == 100


def test_early_checkin_fee_rounding_behavior():
    # Test integer division truncation behavior of nightly_rate * rate // 100
    # 33 * 30 // 100 = 990 // 100 = 9
    assert early_checkin_fee(33, 12, 0) == 9
    # 33 * 50 // 100 = 1650 // 100 = 16
    assert early_checkin_fee(33, 6, 0) == 16


def test_early_checkin_fee_zero_nightly_rate():
    # Nightly rate of 0 should always result in a 0 fee
    assert early_checkin_fee(0, 0, 0) == 0
    assert early_checkin_fee(0, 10, 0) == 0
    assert early_checkin_fee(0, 15, 0) == 0
