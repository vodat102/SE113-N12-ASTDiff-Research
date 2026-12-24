from target import late_checkout_fee


def test_late_checkout_fee_at_exact_twelve_pm_is_zero():
    nightly_rate = 10000
    hour = 12
    minute = 0
    expected_fee = 0

    actual_fee = late_checkout_fee(nightly_rate, hour, minute)

    assert (
        actual_fee == expected_fee
    ), "Checkouts at precisely 12:00 should incur no late checkout fee (0)"


def test_late_checkout_fee_before_twelve_pm_is_zero():
    nightly_rate = 10000
    hour = 11
    minute = 59
    expected_fee = 0

    actual_fee = late_checkout_fee(nightly_rate, hour, minute)

    assert (
        actual_fee == expected_fee
    ), "Checkouts strictly before 12:00 should incur no late checkout fee (0)"
