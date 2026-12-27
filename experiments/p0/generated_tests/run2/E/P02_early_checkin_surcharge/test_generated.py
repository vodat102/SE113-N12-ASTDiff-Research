from target import early_checkin_fee


def test_early_checkin_fee_stable_case():
    nightly_rate = 200
    expected_fee = 100
    actual_fee = early_checkin_fee(nightly_rate, 10, 0)
    assert actual_fee == expected_fee, f"Expected fee {expected_fee} for 10:00 check-in, but got {actual_fee}"


def test_early_checkin_fee_boundary_exact_six():
    nightly_rate = 200
    expected_fee = 100
    actual_fee = early_checkin_fee(nightly_rate, 6, 0)
    assert actual_fee == expected_fee, f"Expected fee {expected_fee} for exact 06:00 boundary check-in, but got {actual_fee}"


def test_early_checkin_fee_boundary_before_six():
    nightly_rate = 200
    expected_fee = 200
    actual_fee = early_checkin_fee(nightly_rate, 5, 59)
    assert actual_fee == expected_fee, f"Expected fee {expected_fee} for 05:59 check-in just before boundary, but got {actual_fee}"
