from target import late_checkout_fee


def test_late_checkout_fee_at_boundary_twelve_hours():
    nightly_rate = 200
    hour = 12
    minute = 0
    expected_fee = 0

    fee = late_checkout_fee(nightly_rate, hour, minute)

    assert fee == expected_fee, f"Expected fee to be {expected_fee} for checkout at 12:00, but got {fee}"


def test_late_checkout_fee_below_twelve_hours():
    nightly_rate = 200
    hour = 11
    minute = 59
    expected_fee = 0

    fee = late_checkout_fee(nightly_rate, hour, minute)

    assert fee == expected_fee, f"Expected fee to be {expected_fee} for checkout at 11:59, but got {fee}"


def test_late_checkout_fee_stable_after_noon():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 60

    fee = late_checkout_fee(nightly_rate, hour, minute)

    assert fee == expected_fee, f"Expected fee to be {expected_fee} for checkout at 14:00, but got {fee}"
