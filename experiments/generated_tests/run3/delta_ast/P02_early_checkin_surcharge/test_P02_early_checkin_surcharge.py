import pytest
from target import early_checkin_fee

BASE_NIGHTLY_RATE = 200


@pytest.mark.parametrize(
    "checkin_hour, checkin_minute, expected_fee",
    [
        (7, 0, 100),  # 7:00 AM returns 50% surcharge ($100 for $200 rate)
    ],
)
def test_early_checkin_fee_behavior_contrast_7am(checkin_hour, checkin_minute, expected_fee):
    """Test behavior contrast for check-in at 7:00 AM (New behavior: 50%)."""
    calculated_fee = early_checkin_fee(BASE_NIGHTLY_RATE, checkin_hour, checkin_minute)
    assert calculated_fee == expected_fee, (
        f"Check-in at {checkin_hour}:{checkin_minute:02d} produced fee {calculated_fee}, "
        f"expected {expected_fee}"
    )


@pytest.mark.parametrize(
    "checkin_hour, checkin_minute, expected_fee",
    [
        (4, 0, 200),  # 4:00 AM returns 100% surcharge ($200 for $200 rate)
    ],
)
def test_early_checkin_fee_behavior_contrast_4am(checkin_hour, checkin_minute, expected_fee):
    """Test behavior contrast for check-in at 4:00 AM (New behavior: 100%)."""
    calculated_fee = early_checkin_fee(BASE_NIGHTLY_RATE, checkin_hour, checkin_minute)
    assert calculated_fee == expected_fee, (
        f"Check-in at {checkin_hour}:{checkin_minute:02d} produced fee {calculated_fee}, "
        f"expected {expected_fee}"
    )


@pytest.mark.parametrize(
    "checkin_hour, checkin_minute, expected_fee",
    [
        (14, 0, 0),  # 2:00 PM incurs 0% surcharge
        (12, 30, 60),  # Between 12:00 PM and 1:59 PM incurs 30% surcharge ($60 for $200 rate)
    ],
)
def test_early_checkin_fee_unchanged_behavior(checkin_hour, checkin_minute, expected_fee):
    """Verify unchanged behavior for standard afternoon and intermediate transition check-ins."""
    calculated_fee = early_checkin_fee(BASE_NIGHTLY_RATE, checkin_hour, checkin_minute)
    assert calculated_fee == expected_fee, (
        f"Unchanged check-in time {checkin_hour}:{checkin_minute:02d} produced fee {calculated_fee}, "
        f"expected {expected_fee}"
    )
