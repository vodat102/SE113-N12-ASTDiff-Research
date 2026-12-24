import pytest
from target import hourly_charge


@pytest.mark.parametrize(
    "hours, nightly_rate, expected_charge, description",
    [
        (
            4,
            100000,
            40000,
            "Decreased extra hour rate from 15% to 10% for 4 hours",
        ),
        (
            11,
            100000,
            110000,
            "Removed 100% cap allowing charge to exceed nightly rate at 11 hours",
        ),
    ],
)
def test_new_behavior_diffs(hours, nightly_rate, expected_charge, description):
    result = hourly_charge(nightly_rate, hours)
    assert (
        result == expected_charge
    ), f"Failed: {description}. Expected {expected_charge}, got {result}"


def test_behavior_at_threshold_cap_removal():
    nightly_rate = 100000
    hours = 10
    expected_charge = 100000
    result = hourly_charge(nightly_rate, hours)
    assert (
        result == expected_charge
    ), f"Failed at exact old cap threshold (10 hours): expected {expected_charge}, got {result}"


def test_unchanged_behavior_short_duration():
    nightly_rate = 100000
    hours = 3
    expected_charge = 30000
    result = hourly_charge(nightly_rate, hours)
    assert (
        result == expected_charge
    ), f"Failed unchanged baseline for 3 hours or fewer: expected {expected_charge}, got {result}"


def test_unchanged_behavior_zero_hours():
    nightly_rate = 100000
    hours = 0
    expected_charge = 0
    result = hourly_charge(nightly_rate, hours)
    assert (
        result == expected_charge
    ), f"Failed unchanged baseline for 0 hours: expected {expected_charge}, got {result}"
