from target import hourly_charge


def test_hourly_charge_boundary_low_hours():
    expected_charge = 300
    actual_charge = hourly_charge(1000, 3)
    assert actual_charge == expected_charge, f"Expected {expected_charge}, got {actual_charge}"


def test_hourly_charge_stable_case():
    expected_charge = 450
    actual_charge = hourly_charge(1000, 4)
    assert actual_charge == expected_charge, f"Expected {expected_charge}, got {actual_charge}"


def test_hourly_charge_boundary_high_hours_after():
    expected_charge = 1000
    actual_charge = hourly_charge(1000, 10)
    assert actual_charge == expected_charge, f"Expected {expected_charge}, got {actual_charge}"
