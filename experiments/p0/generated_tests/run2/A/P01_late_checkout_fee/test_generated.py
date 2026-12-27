from target import late_checkout_fee


def test_late_checkout_fee_boundary_rate_tier():
    nightly_rate = 200
    hour = 12
    minute = 0
    expected_fee = 0
    assert (
        late_checkout_fee(nightly_rate, hour, minute) == expected_fee
    ), "Fee should be zero at the twelve-hour boundary."


def test_late_checkout_fee_stable_mid_tier():
    nightly_rate = 150
    hour = 14
    minute = 30
    expected_fee = 45
    assert (
        late_checkout_fee(nightly_rate, hour, minute) == expected_fee
    ), "Fee should calculate correctly for the thirty percent tier."


def test_late_checkout_fee_highest_tier():
    nightly_rate = 300
    hour = 19
    minute = 0
    expected_fee = 300
    assert (
        late_checkout_fee(nightly_rate, hour, minute) == expected_fee
    ), "Fee should apply the maximum one hundred percent rate beyond eighteen hours."
