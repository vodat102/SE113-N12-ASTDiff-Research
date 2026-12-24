import pytest
from target import early_checkin_fee


@pytest.mark.parametrize(
    "hour, minute, expected_rate, expected_fee",
    [
        (5, 30, 1.00, 100.0),  # Extremely early arrival (05:30) returns 100% surcharge
        (7, 0, 0.50, 50.0),    # Arrival at 07:00 returns 50% surcharge
        (13, 0, 0.30, 30.0),   # Arrival at 13:00 returns 30% surcharge
    ],
)
def t_behavior_contrast(hour, minute, expected_rate, expected_fee):
    """Test behavior contrast scenarios where old and new behaviors differ or align as expected."""
    standard_nightly_rate = 100.0
    fee = early_checkin_fee(standard_nightly_rate, hour, minute)
    assert fee == expected_fee, f"Check-in fee for {hour:02d}:{minute:02d} with rate {standard_nightly_rate} calculated incorrectly."


def test_extreme_early_boundary_before_six():
    """Boundary test for 05:59, ensuring it triggers the new 100% surcharge tier."""
    standard_nightly_rate = 200.0
    expected_fee = 200.0
    fee = early_checkin_fee(standard_nightly_rate, hour=5, minute=59)
    assert fee == expected_fee, "Check-in at 05:59 should incur a 100% surcharge under BR-10."


def test_critical_boundary_at_six():
    """Critical boundary test at exactly 06:00 separating the 100% and 50% tiers."""
    standard_nightly_rate = 100.0
    expected_fee = 50.0
    fee = early_checkin_fee(standard_nightly_rate, hour=6, minute=0)
    assert fee == expected_fee, "Check-in at exactly 06:00 must incur the 50% surcharge tier."


@pytest.mark.parametrize(
    "hour, minute, expected_fee",
    [
        (14, 0, 0.0),    # Check-in at or after 14:00 incurs 0% surcharge
        (12, 30, 30.0),  # Check-in between 12:00 and 13:59 incurs 30% surcharge
        (9, 0, 50.0),    # Check-in between 06:00 and 11:59 incurs 50% surcharge
    ],
)
def test_unchanged_behavior(hour, minute, expected_fee):
    """Ensure unchanged behavior remains intact for standard check-in time windows."""
    standard_nightly_rate = 100.0
    fee = early_checkin_fee(standard_nightly_rate, hour, minute)
    assert fee == expected_fee, f"Unchanged behavior violated for check-in at {hour:02d}:{minute:02d}."
