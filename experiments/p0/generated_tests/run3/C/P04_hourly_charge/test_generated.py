from target import hourly_charge
import pytest


def test_hourly_charge_below_boundary_before():
    nightly_rate_val = 100000
    hours_val = 3
    expected_charge = 30000
    actual_charge = hourly_charge(nightly_rate_val, hours_val)
    assert actual_charge == expected_charge, f"Expected hourly charge for hours <= 3 to be {expected_charge}, but got {actual_charge}"


def test_hourly_charge_above_boundary_before():
    nightly_rate_val = 100000
    hours_val = 4
    expected_charge = 45000
    actual_charge = hourly_charge(nightly_rate_val, hours_val)
    assert actual_charge == expected_charge, f"Expected hourly charge for hours > 3 under the old implementation to be {expected_charge}, but got {actual_charge}"


def test_hourly_charge_stable_case_before():
    nightly_rate_val = 200000
    hours_val = 2
    expected_charge = 60000
    actual_charge = hourly_charge(nightly_rate_val, hours_val)
    assert actual_charge == expected_charge, f"Expected stable hourly charge to be {expected_charge}, but got {actual_charge}"
