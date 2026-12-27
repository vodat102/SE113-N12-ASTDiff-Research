from target import hourly_charge
import pytest

def test_hourly_charge_boundary_case():
    nightly_rate = 1000
    hours = 3
    expected_charge = 300
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected hourly charge for 3 hours at rate {nightly_rate} to be {expected_charge}, but got {actual_charge}"

def test_hourly_charge_stable_case_short():
    nightly_rate = 2000
    hours = 2
    expected_charge = 600
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected hourly charge for 2 hours at rate {nightly_rate} to be {expected_charge}, but got {actual_charge}"

def test_hourly_charge_stable_case_long():
    nightly_rate = 1000
    hours = 5
    expected_charge = 500
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected hourly charge for 5 hours at rate {nightly_rate} to be {expected_charge}, but got {actual_charge}"
