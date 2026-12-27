from target import hourly_charge
import pytest


def test_hourly_charge_hours_boundary():
    nightly_rate = 1000
    hours = 3
    expected_charge = 300
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected hourly charge for boundary hours {hours} to be {expected_charge}, but got {actual_charge}"


def test_hourly_charge_hours_above_boundary():
    nightly_rate = 1000
    hours = 4
    expected_charge = 400
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected hourly charge for hours {hours} under current code behavior to be {expected_charge}, but got {actual_charge}"


def test_hourly_charge_stable_case():
    nightly_rate = 2000
    hours = 2
    expected_charge = 600
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected stable hourly charge for hours {hours} to be {expected_charge}, but got {actual_charge}"
