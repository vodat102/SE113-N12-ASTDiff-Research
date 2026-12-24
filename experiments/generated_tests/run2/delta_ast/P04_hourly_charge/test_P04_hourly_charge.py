from target import hourly_charge
import pytest


@pytest.mark.parametrize(
    "hours, nightly_rate, expected_charge",
    [
        (4, 100000, 40000),
        (11, 100000, 110000),
    ],
)
def test_hourly_charge_new_pricing_behavior(hours, nightly_rate, expected_charge):
    """Verify that the new rate of increase (10% per extra hour after 3)

    and the removal of the 100% cap are correctly applied.
    These tests fail under the old pricing logic (which had 15% increment and a 100% cap).
    """
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, (
        f"For {hours} hours at nightly rate {nightly_rate}, "
        f"expected charge to be {expected_charge}, but got {actual_charge}"
    )


@pytest.mark.parametrize(
    "hours, nightly_rate, expected_charge",
    [
        (1, 100000, 30000),
        (3, 100000, 30000),
    ],
)
def test_hourly_charge_unchanged_behavior(hours, nightly_rate, expected_charge):
    """Verify that hourly charges for hours <= 3 remain unchanged (30% ratio)."""
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, (
        f"For {hours} hours at nightly rate {nightly_rate}, "
        f"expected charge to remain {expected_charge}, but got {actual_charge}"
    )
