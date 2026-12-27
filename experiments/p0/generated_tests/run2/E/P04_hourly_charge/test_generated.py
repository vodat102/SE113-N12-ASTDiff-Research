from target import hourly_charge


def test_hourly_charge_base_tier_stable():
    nightly_rate = 1000
    hours = 3
    expected_charge = 300
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for base tier hours, but got {actual_charge}"


def test_hourly_charge_first_extra_hour_boundary():
    nightly_rate = 1000
    hours = 4
    expected_charge = 400
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for first extra hour after change, but got {actual_charge}"


def test_hourly_charge_exceeding_old_cap_boundary():
    nightly_rate = 1000
    hours = 12
    expected_charge = 1200
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected {expected_charge} for hours exceeding old cap, but got {actual_charge}"
