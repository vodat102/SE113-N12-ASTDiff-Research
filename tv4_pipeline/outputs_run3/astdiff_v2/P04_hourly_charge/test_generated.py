from target import hourly_charge


def test_hourly_charge_exceeds_cap_new_behavior():
    nightly_rate = 1000000
    hours = 11
    expected_charge = 1100000
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, (
        f"Expected charge for {hours} hours (110% of nightly rate) to be {expected_charge}, "
        f"but got {actual_charge}. This indicates the old 100% cap is still active."
    )


def test_hourly_charge_within_initial_window_unchanged():
    nightly_rate = 1000000
    hours = 3
    expected_charge = 300000
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, (
        f"Expected charge for {hours} hours to remain unchanged at {expected_charge}, "
        f"but got {actual_charge}."
    )
