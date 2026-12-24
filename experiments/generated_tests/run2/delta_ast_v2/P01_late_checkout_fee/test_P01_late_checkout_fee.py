from target import late_checkout_fee


def test_late_checkout_fee_at_exact_threshold_noon():
    nightly_rate = 1000.0
    hour = 12
    minute = 0
    expected_fee = 0.0

    actual_fee = late_checkout_fee(nightly_rate, hour, minute)

    assert (
        actual_fee == expected_fee
    ), "Checkout at exactly 12:00 PM must return a 0% fee (0.0) under the new <= threshold rule."


def test_late_checkout_fee_strictly_before_noon():
    nightly_rate = 1000.0
    hour = 11
    minute = 59
    expected_fee = 0.0

    actual_fee = late_checkout_fee(nightly_rate, hour, minute)

    assert (
        actual_fee == expected_fee
    ), "Checkout before 12:00 PM must continue to return a 0% fee (0.0) under unchanged behavior."
