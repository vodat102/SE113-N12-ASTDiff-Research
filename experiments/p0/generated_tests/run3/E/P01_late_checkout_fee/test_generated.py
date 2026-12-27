from target import late_checkout_fee


def test_late_checkout_fee_boundary_exact_threshold():
    nightly_rate = 200
    hour = 12
    minute = 0
    expected_fee = 0
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee of {expected_fee} for checkout at {hour}:{minute} with nightly rate {nightly_rate}, but got {actual_fee}."


def test_late_checkout_fee_stable_below_threshold():
    nightly_rate = 200
    hour = 11
    minute = 59
    expected_fee = 0
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee of {expected_fee} for checkout at {hour}:{minute} with nightly rate {nightly_rate}, but got {actual_fee}."


def test_late_checkout_fee_stable_above_threshold():
    nightly_rate = 200
    hour = 12
    minute = 1
    expected_fee = 60
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee of {expected_fee} for checkout at {hour}:{minute} with nightly rate {nightly_rate}, but got {actual_fee}."
