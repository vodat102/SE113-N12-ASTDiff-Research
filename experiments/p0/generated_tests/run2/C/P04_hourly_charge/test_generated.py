from target import hourly_charge
import pytest


def test_hourly_charge_boundary_hours():
    nightly_rate = 1000
    hours = 3
    expected_charge = 300
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected boundary charge {expected_charge} for {hours} hours, but got {actual_charge}"


def test_hourly_charge_stable_hours():
    nightly_rate = 1000
    hours = 2
    expected_charge = 300
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected stable charge {expected_charge} for {hours} hours, but got {actual_charge}"


def test_hourly_charge_extended_hours():
    nightly_rate = 1000
    hours = 4
    expected_charge = 400
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected charge {expected_charge} for {hours} hours under current behavior, but got {actual_charge}"
