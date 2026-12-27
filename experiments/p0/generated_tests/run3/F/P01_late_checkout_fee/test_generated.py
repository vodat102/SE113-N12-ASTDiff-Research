from target import late_checkout_fee


def test_late_checkout_fee_exact_threshold_boundary():
    nightly_rate = 200
    hour = 12
    minute = 0
    expected_fee = 0
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee for checkout at 12:00 to be {expected_fee}, but got {actual_fee}"


def test_late_checkout_fee_minute_before_threshold_boundary():
    nightly_rate = 200
    hour = 11
    minute = 59
    expected_fee = 0
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee for checkout at 11:59 to be {expected_fee}, but got {actual_fee}"


def test_late_checkout_fee_minute_after_threshold_stable():
    nightly_rate = 200
    hour = 12
    minute = 1
    expected_fee = 60
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee for checkout at 12:01 to be {expected_fee}, but got {actual_fee}"
