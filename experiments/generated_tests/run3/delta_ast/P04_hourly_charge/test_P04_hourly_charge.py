from decimal import Decimal
import pytest
from target import hourly_charge


@pytest.mark.parametrize(
    "hours,nightly_rate,expected_charge",
    [
        (
            4,
            Decimal("100000"),
            Decimal("40000"),
        ),  # 40% of nightly rate under new logic
        (
            8,
            Decimal("100000"),
            Decimal("80000"),
        ),  # 80% of nightly rate (no longer capped at 100%)
        (
            10,
            Decimal("100000"),
            Decimal("100000"),
        ),  # 100% of nightly rate at 10 hours
        (
            12,
            Decimal("100000"),
            Decimal("120000"),
        ),  # 120% of nightly rate (cap successfully removed)
    ],
)
def test_hourly_charge_behavior_contrast(hours, nightly_rate, expected_charge):
    """Test scenarios where the old behavior and new behavior differ due to changed increment and cap removal."""
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, (
        f"Mismatch in hourly charge for {hours} hours with nightly rate {nightly_rate}. "
        f"Expected {expected_charge}, got {actual_charge}."
    )


@pytest.mark.parametrize(
    "hours,nightly_rate,expected_charge",
    [
        (
            2,
            Decimal("100000"),
            Decimal("30000"),
        ),  # Below threshold, returns base 30%
        (
            3,
            Decimal("100000"),
            Decimal("30000"),
        ),  # Exactly at threshold, returns base 30%
    ],
)
def test_hourly_charge_unchanged_behavior(hours, nightly_rate, expected_charge):
    """Verify that calculations for hours at or below the 3-hour threshold remain unchanged at 30%."""
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, (
        f"Unchanged behavior regression failure for {hours} hours. "
        f"Expected {expected_charge}, got {actual_charge}."
    )
