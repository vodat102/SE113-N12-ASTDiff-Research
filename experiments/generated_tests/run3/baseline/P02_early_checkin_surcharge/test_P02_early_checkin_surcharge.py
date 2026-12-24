from target import early_checkin_fee, early_checkin_rate
import pytest


def test_early_checkin_fee_standard_after_14_hours():
    # Check-in at or after 14:00 (2:00 PM) should result in a 0% fee (0)
    assert early_checkin_fee(200, 14, 0) == 0
    assert early_checkin_fee(200, 15, 30) == 0
    assert early_checkin_fee(200, 23, 59) == 0


def test_early_checkin_fee_boundary_14_hours():
    # Exactly 14:00 (840 minutes) is 0% surcharge
    assert early_checkin_fee(300, 14, 0) == 0


def test_early_checkin_fee_between_12_and_14_hours():
    # Check-in between 12:00 and 13:59 should result in a 30% fee
    # 30% of 100 = 30
    assert early_checkin_fee(100, 12, 0) == 30
    assert early_checkin_fee(100, 13, 59) == 30
    # 30% of 250 = 75
    assert early_checkin_fee(250, 13, 0) == 75


def test_early_checkin_fee_between_6_and_12_hours():
    # Check-in between 06:00 and 11:59 should result in a 50% fee
    # 50% of 100 = 50
    assert early_checkin_fee(100, 6, 0) == 50
    assert early_checkin_fee(100, 11, 59) == 50
    # 50% of 200 = 100
    assert early_checkin_fee(200, 9, 30) == 100


def test_early_checkin_fee_before_6_hours():
    # Check-in before 06:00 should result in a 100% fee (full night rate)
    assert early_checkin_fee(150, 5, 59) == 150
    assert early_checkin_fee(150, 0, 0) == 150
    assert early_checkin_fee(150, 3, 45) == 150


def test_early_checkin_fee_default_minute():
    # Verify that minute defaults to 0 when not provided
    # 10:00 -> 50% surcharge
    assert early_checkin_fee(200, 10) == 100
    # 14:00 -> 0% surcharge
    assert early_checkin_fee(200, 14) == 0


def test_early_checkin_fee_rounding_integer_division():
    # Test integer arithmetic behavior (nightly_rate * rate // 100)
    # 30% of 99 = 29.7 -> integer division // 100 gives 29
    assert early_checkin_fee(99, 12, 0) == 29
    # 50% of 99 = 49.5 -> integer division // 100 gives 49
    assert early_checkin_fee(99, 6, 0) == 49


def test_early_checkin_fee_zero_nightly_rate():
    # If nightly rate is 0, fee should always be 0
    assert early_checkin_fee(0, 2, 30) == 0
    assert early_checkin_fee(0, 13, 0) == 0
    assert early_checkin_fee(0, 15, 0) == 0
