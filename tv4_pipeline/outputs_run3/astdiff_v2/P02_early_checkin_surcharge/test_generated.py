import pytest
from target import early_checkin_fee


def test_early_checkin_fee_at_boundary_0600():
    """Verify fee for check-in at 06:00 AM (t = 360), returning the 50% rate instead of 100%."""
    nightly_rate = 10000
    expected_fee = 5000
    actual_fee = early_checkin_fee(nightly_rate, hour=6, minute=0)
    assert actual_fee == expected_fee, "Check-in at 06:00 AM must yield a 50% surcharge fee."


def test_early_checkin_fee_unchanged_afternoon():
    """Verify unchanged behavior for check-ins at or after 14:00 (t >= 840) resulting in 0% fee."""
    nightly_rate = 10000
    expected_fee = 0
    actual_fee = early_checkin_fee(nightly_rate, hour=14, minute=0)
    assert actual_fee == expected_fee, "Check-in at or after 14:00 must yield a 0% surcharge fee."
