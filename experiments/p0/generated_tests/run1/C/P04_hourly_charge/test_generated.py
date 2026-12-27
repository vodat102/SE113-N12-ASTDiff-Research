from target import hourly_charge
import pytest


def test_hourly_charge_boundary_low_hours():
    nightly_rate = 100000
    hours = 3
    expected_charge = 30000
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for {hours} hours, but got {actual_charge}"


def test_hourly_charge_boundary_step_change():
    nightly_rate = 100000
    hours = 4
    expected_charge = 40000
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for {hours} hours, but got {actual_charge}"


def test_hourly_charge_stable_case():
    nightly_rate = 200000
    hours = 2
    expected_charge = 60000
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for {hours} hours, but got {actual_charge}"
