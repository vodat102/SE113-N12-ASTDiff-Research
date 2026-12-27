from target import hourly_charge


def test_hourly_charge_low_hours_boundary():
    nightly_rate = 1000000
    hours = 3
    expected_charge = 300000
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for {hours} hours, but got {actual_charge}"


def test_hourly_charge_extended_hours_boundary():
    nightly_rate = 1000000
    hours = 4
    expected_charge = 400000
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for {hours} hours, but got {actual_charge}"


def test_hourly_charge_stable_case():
    nightly_rate = 2000000
    hours = 5
    expected_charge = 1000000
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for {hours} hours at rate {nightly_rate}, but got {actual_charge}"
