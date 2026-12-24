import pytest
from target import early_checkin_fee

BASE_NIGHTLY_RATE = 200.0


@pytest.mark.parametrize(
    "hour, minute, expected_fee",
    [
        (8, 0, 100.0),  # 50% surcharge of 200.0 (New behavior, old was 200.0)
    ],
)
def test_new_behavior_granular_tier_morning_arrival(hour, minute, expected_fee):
    """Verify that check-in at 08:00 incurs the new 50% surcharge tier."""
    calculated_fee = early_checkin_fee(BASE_NIGHTLY_RATE, hour=hour, minute=minute)
    assert calculated_fee == expected_fee, (
        f"Expected fee of {expected_fee} for check-in at {hour:02d}:{minute:02d}, "
        f"got {calculated_fee}"
    )


@pytest.mark.parametrize(
    "hour, minute, expected_fee",
    [
        (4, 0, 200.0),  # 100% surcharge of 200.0 (Unchanged behavior)
    ],
)
def test_unchanged_behavior_extreme_early_arrival(hour, minute, expected_fee):
    """Verify that extremely early check-ins before 06:00 maintain the 100% surcharge."""
    calculated_fee = early_checkin_fee(BASE_NIGHTLY_RATE, hour=hour, minute=minute)
    assert calculated_fee == expected_fee, (
        f"Expected fee of {expected_fee} for check-in at {hour:02d}:{minute:02d}, "
        f"got {calculated_fee}"
    )


@pytest.mark.parametrize(
    "hour, minute, expected_fee",
    [
        (15, 0, 0.0),  # 0% surcharge at or after 14:00 (Unchanged behavior)
    ],
)
def test_unchanged_behavior_standard_arrival(hour, minute, expected_fee):
    """Verify that check-ins at or after 14:00 continue to incur a 0% surcharge."""
    calculated_fee = early_checkin_fee(BASE_NIGHTLY_RATE, hour=hour, minute=minute)
    assert calculated_fee == expected_fee, (
        f"Expected fee of {expected_fee} for check-in at {hour:02d}:{minute:02d}, "
        f"got {calculated_fee}"
    )
