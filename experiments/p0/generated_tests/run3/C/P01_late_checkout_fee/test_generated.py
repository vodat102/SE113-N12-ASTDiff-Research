from target import late_checkout_fee


def test_late_checkout_fee_boundary_case():
    nightly_rate = 200
    hour = 12
    minute = 0
    expected_fee = 0
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee to be {expected_fee} for exactly 12:00, but got {actual_fee}"


def test_late_checkout_fee_stable_case_before_noon():
    nightly_rate = 200
    hour = 10
    minute = 30
    expected_fee = 0
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee to be {expected_fee} for 10:30, but got {actual_fee}"


def test_late_checkout_fee_stable_case_afternoon():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 60
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee to be {expected_fee} for 14:00, but got {actual_fee}"
