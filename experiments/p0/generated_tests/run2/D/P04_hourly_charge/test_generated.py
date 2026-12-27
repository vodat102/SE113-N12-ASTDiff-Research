from target import hourly_charge


def test_hourly_charge_boundary_low_hours():
    nightly_rate = 1000
    hours = 3
    expected_charge = 300
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for 3 hours, but got {actual_charge}"


def test_hourly_charge_stable_zero_hours():
    nightly_rate = 1000
    hours = 0
    expected_charge = 300
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for 0 hours, but got {actual_charge}"


def test_hourly_charge_modified_ratio_exceeding_cap():
    nightly_rate = 1000
    hours = 10
    expected_charge = 1000
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for 10 hours under new ratio, but got {actual_charge}"
