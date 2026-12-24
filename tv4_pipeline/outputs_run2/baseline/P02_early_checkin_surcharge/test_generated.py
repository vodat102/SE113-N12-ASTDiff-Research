from target import early_checkin_fee, early_checkin_rate
import pytest


def test_early_checkin_fee_standard_after_14_hours():
    """Check-in at or after 14:00 (2:00 PM) incurs 0% surcharge."""
    assert early_checkin_fee(100, 14, 0) == 0
    assert early_checkin_fee(200, 15, 30) == 0
    assert early_checkin_fee(150, 23, 59) == 0


def test_early_checkin_fee_boundary_14_hours():
    """Exact boundary at 14:00 should result in 0 fee."""
    assert early_checkin_fee(100, 14, 0) == 0


def test_early_checkin_fee_between_12_and_14_hours():
    """Check-in between 12:00 and 13:59 incurs a 30% surcharge."""
    assert early_checkin_fee(100, 12, 0) == 30
    assert early_checkin_fee(100, 13, 59) == 30
    assert early_checkin_fee(200, 12, 30) == 60


def test_early_checkin_fee_between_6_and_12_hours():
    """Check-in between 06:00 and 11:59 incurs a 50% surcharge."""
    assert early_checkin_fee(100, 6, 0) == 50
    assert early_checkin_fee(100, 11, 59) == 50
    assert early_checkin_fee(300, 9, 15) == 150


def test_early_checkin_fee_before_6_hours():
    """Check-in before 06:00 incurs a 100% surcharge."""
    assert early_checkin_fee(100, 5, 59) == 100
    assert early_checkin_fee(150, 0, 0) == 150
    assert early_checkin_fee(250, 3, 45) == 250


def test_early_checkin_fee_default_minute():
    """Minute parameter defaults to 0 when omitted."""
    # 13:00 -> 30% surcharge
    assert early_checkin_fee(100, 13) == 30
    # 14:00 -> 0% surcharge
    assert early_checkin_fee(100, 14) == 0
    # 05:00 -> 100% surcharge
    assert early_checkin_fee(100, 5) == 100


def test_early_checkin_fee_integer_arithmetic():
    """Ensure integer division works correctly with odd nightly rates."""
    # Rate 99, 30% surcharge: 99 * 30 // 100 = 2970 // 100 = 29
    assert early_checkin_fee(99, 12, 0) == 29
    # Rate 99, 50% surcharge: 99 * 50 // 100 = 4950 // 100 = 49
    assert early_checkin_fee(99, 6, 0) == 49
    # Rate 99, 100% surcharge: 99 * 100 // 100 = 99
    assert early_checkin_fee(99, 5, 59) == 99
