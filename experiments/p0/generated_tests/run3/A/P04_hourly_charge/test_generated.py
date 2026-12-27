from target import hourly_charge


def test_hourly_charge_boundary_low():
    nightly_rate = 1000
    hours = 1
    expected_charge = 300
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for {hours} hours, but got {actual_charge}"


def test_hourly_charge_boundary_high():
    nightly_rate = 1000
    hours = 10
    expected_charge = 1000
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for {hours} hours, but got {actual_charge}"


def test_hourly_charge_stable_mid():
    nightly_rate = 1000
    hours = 4
    expected_charge = 400
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for {hours} hours, but got {actual_charge}"
