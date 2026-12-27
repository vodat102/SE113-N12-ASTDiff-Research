from target import late_checkout_fee


def test_late_checkout_fee_before_threshold():
    nightly_rate = 200
    expected_fee = 0
    actual_fee = late_checkout_fee(nightly_rate, 11, 59)
    assert actual_fee == expected_fee, f"Expected fee for 11:59 AM to be {expected_fee}, but got {actual_fee}"


def test_late_checkout_fee_exact_threshold():
    nightly_rate = 200
    expected_fee = 0
    actual_fee = late_checkout_fee(nightly_rate, 12, 0)
    assert actual_fee == expected_fee, f"Expected fee for exactly 12:00 PM to be {expected_fee}, but got {actual_fee}"


def test_late_checkout_fee_after_threshold():
    nightly_rate = 200
    expected_fee = 60
    actual_fee = late_checkout_fee(nightly_rate, 12, 1)
    assert actual_fee == expected_fee, f"Expected fee for 12:01 PM to be {expected_fee}, but got {actual_fee}"
