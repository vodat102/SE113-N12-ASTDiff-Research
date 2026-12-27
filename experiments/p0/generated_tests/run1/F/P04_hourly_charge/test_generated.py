from target import hourly_charge
import pytest

def test_hourly_charge_boundary_first_extra_hour():
    nightly_rate = 10000
    hours = 4
    expected_charge = 4000
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected hourly charge for {hours} hours at nightly rate {nightly_rate} to be {expected_charge}, but got {actual_charge}"

def test_hourly_charge_boundary_exceeding_previous_cap():
    nightly_rate = 10000
    hours = 8
    expected_charge = 8000
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected hourly charge for {hours} hours at nightly rate {nightly_rate} to be {expected_charge}, but got {actual_charge}"

def test_hourly_charge_stable_base_hours():
    nightly_rate = 10000
    hours = 3
    expected_charge = 3000
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected hourly charge for {hours} hours at nightly rate {nightly_rate} to be {expected_charge}, but got {actual_charge}"
