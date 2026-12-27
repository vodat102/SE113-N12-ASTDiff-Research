from target import late_checkout_fee


def test_late_checkout_fee_boundary_exact_noon():
    nightly_rate = 200
    hour = 12
    minute = 0
    expected_fee = 0
    fee = late_checkout_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, f"Expected fee {expected_fee} for checkout at {hour}:{minute:02d}, but got {fee}"


def test_late_checkout_fee_stable_before_noon():
    nightly_rate = 200
    hour = 11
    minute = 59
    expected_fee = 0
    fee = late_checkout_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, f"Expected fee {expected_fee} for checkout at {hour}:{minute:02d}, but got {fee}"


def test_late_checkout_fee_stable_after_noon():
    nightly_rate = 200
    hour = 12
    minute = 1
    expected_fee = 60
    fee = late_checkout_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, f"Expected fee {expected_fee} for checkout at {hour}:{minute:02d}, but got {fee}"
