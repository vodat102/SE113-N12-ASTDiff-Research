from target import early_checkin_fee


def test_early_checkin_fee_stable_case():
    nightly_rate = 200
    expected_fee = 0
    actual_fee = early_checkin_fee(nightly_rate, 14, 0)
    assert actual_fee == expected_fee, f"Expected check-in fee at 14:00 to be {expected_fee}, but got {actual_fee}"


def test_early_checkin_fee_boundary_case_on_threshold():
    nightly_rate = 200
    expected_fee = 100
    actual_fee = early_checkin_fee(nightly_rate, 6, 0)
    assert actual_fee == expected_fee, f"Expected check-in fee at boundary 06:00 to be {expected_fee}, but got {actual_fee}"


def test_early_checkin_fee_boundary_case_below_threshold():
    nightly_rate = 200
    expected_fee = 200
    actual_fee = early_checkin_fee(nightly_rate, 5, 59)
    assert actual_fee == expected_fee, f"Expected check-in fee just below boundary at 05:59 to be {expected_fee}, but got {actual_fee}"
