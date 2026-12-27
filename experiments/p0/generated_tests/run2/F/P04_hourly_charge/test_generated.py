from target import hourly_charge


def test_hourly_charge_base_tier_boundary():
    nightly_rate = 1000000
    hours = 3
    expected_charge = 300000

    actual_charge = hourly_charge(nightly_rate, hours)

    assert actual_charge == expected_charge, f"Expected hourly charge for 3 hours to be {expected_charge}, but got {actual_charge}"


def test_hourly_charge_first_extra_hour():
    nightly_rate = 1000000
    hours = 4
    expected_charge = 400000

    actual_charge = hourly_charge(nightly_rate, hours)

    assert actual_charge == expected_charge, f"Expected hourly charge for 4 hours to be {expected_charge}, but got {actual_charge}"


def test_hourly_charge_exceeding_old_cap():
    nightly_rate = 1000000
    hours = 12
    expected_charge = 1200000

    actual_charge = hourly_charge(nightly_rate, hours)

    assert actual_charge == expected_charge, f"Expected hourly charge for 12 hours to be {expected_charge}, but got {actual_charge}"
