from target import late_checkout_fee


def test_late_checkout_fee_boundary_rate_tier_zero():
    nightly_rate = 200
    hour = 12
    minute = 0
    expected_fee = 0
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee for checkout at {hour}:{minute:02d} with nightly rate {nightly_rate} to be {expected_fee}, but got {actual_fee}"


def test_late_checkout_fee_boundary_rate_tier_thirty():
    nightly_rate = 200
    hour = 15
    minute = 0
    expected_fee = 60
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee for checkout at {hour}:{minute:02d} with nightly rate {nightly_rate} to be {expected_fee}, but got {actual_fee}"


def test_late_checkout_fee_stable_case_fifty():
    nightly_rate = 300
    hour = 17
    minute = 30
    expected_fee = 150
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee for checkout at {hour}:{minute:02d} with nightly rate {nightly_rate} to be {expected_fee}, but got {actual_fee}"
