from target import late_checkout_fee


def test_late_checkout_fee_boundary_case():
    nightly_rate = 200
    hour = 12
    minute = 0
    expected_fee = 0
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected boundary checkout fee at 12:00 to be {expected_fee}, but got {actual_fee}"


def test_late_checkout_fee_stable_case_tier_one():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 60
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected stable checkout fee at 14:00 to be {expected_fee}, but got {actual_fee}"


def test_late_checkout_fee_stable_case_tier_two():
    nightly_rate = 200
    hour = 17
    minute = 0
    expected_fee = 100
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected stable checkout fee at 17:00 to be {expected_fee}, but got {actual_fee}"
