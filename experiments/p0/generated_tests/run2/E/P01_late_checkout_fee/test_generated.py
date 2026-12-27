from target import late_checkout_fee


def test_late_checkout_fee_boundary_noon():
    nightly_rate = 200
    expected_fee = 0
    actual_fee = late_checkout_fee(nightly_rate, 12, 0)
    assert actual_fee == expected_fee, f"Expected fee for checkout at exactly 12:00 to be {expected_fee}, but got {actual_fee}"


def test_late_checkout_fee_stable_before_noon():
    nightly_rate = 200
    expected_fee = 0
    actual_fee = late_checkout_fee(nightly_rate, 11, 59)
    assert actual_fee == expected_fee, f"Expected fee for checkout at 11:59 to be {expected_fee}, but got {actual_fee}"


def test_late_checkout_fee_stable_after_noon():
    nightly_rate = 200
    expected_fee = 60
    actual_fee = late_checkout_fee(nightly_rate, 12, 1)
    assert actual_fee == expected_fee, f"Expected fee for checkout at 12:01 to be {expected_fee}, but got {actual_fee}"
