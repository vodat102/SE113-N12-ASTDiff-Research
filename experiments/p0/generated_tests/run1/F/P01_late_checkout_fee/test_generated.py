from target import late_checkout_fee


def test_late_checkout_fee_at_exact_boundary():
    nightly_rate = 200
    hour = 12
    minute = 0
    expected_fee = 0

    actual_fee = late_checkout_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected fee of {expected_fee} for checkout at {hour}:{minute:02d}, but got {actual_fee}"


def test_late_checkout_fee_just_before_boundary():
    nightly_rate = 200
    hour = 11
    minute = 59
    expected_fee = 0

    actual_fee = late_checkout_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected fee of {expected_fee} for checkout at {hour}:{minute:02d}, but got {actual_fee}"


def test_late_checkout_fee_just_after_boundary():
    nightly_rate = 200
    hour = 12
    minute = 1
    expected_fee = 60

    actual_fee = late_checkout_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected fee of {expected_fee} for checkout at {hour}:{minute:02d}, but got {actual_fee}"
