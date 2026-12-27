from target import hourly_charge

def test_hourly_charge_stable_case():
    nightly_rate = 1000.0
    hours = 3
    expected_charge = 300.0
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected hourly charge for stable case to be {expected_charge}, but got {actual_charge}"

def test_hourly_charge_boundary_case_eight_hours():
    nightly_rate = 1000.0
    hours = 8
    expected_charge = 800.0
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected hourly charge for 8 hours to be {expected_charge} due to new ratio of 80%, but got {actual_charge}"

def test_hourly_charge_boundary_case_eleven_hours():
    nightly_rate = 1000.0
    hours = 11
    expected_charge = 1100.0
    actual_charge = hourly_charge(nightly_rate, hours)
    assert actual_charge == expected_charge, f"Expected hourly charge for 11 hours to be {expected_charge} because the cap is removed and ratio exceeds 100%, but got {actual_charge}"
