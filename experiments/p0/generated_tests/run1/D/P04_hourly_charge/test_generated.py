from target import hourly_charge


def test_hourly_charge_boundary_low_hours():
    nightly_rate = 1000
    hours = 3
    expected_charge = 300
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for 3 hours, but got {actual_charge}"


def test_hourly_charge_stable_standard_hours():
    nightly_rate = 1000
    hours = 2
    expected_charge = 300
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for 2 hours, but got {actual_charge}"


def test_hourly_charge_boundary_high_hours_after_change():
    nightly_rate = 1000
    hours = 10
    expected_charge = 1000
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for 10 hours under the new ratio, but got {actual_charge}"
