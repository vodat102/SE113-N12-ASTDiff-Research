from target import late_checkout_fee


def test_late_checkout_fee_before_threshold():
    nightly_rate = 200
    hour = 11
    minute = 0
    expected_fee = 0
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee for checkout before 12:00 to be {expected_fee}, but got {actual_fee}"


def test_late_checkout_fee_at_boundary():
    nightly_rate = 200
    hour = 12
    minute = 0
    expected_fee = 0
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee for checkout at 12:00 boundary to be {expected_fee}, but got {actual_fee}"


def test_late_checkout_fee_stable_tier():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 60
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee for stable tier checkout at 14:00 to be {expected_fee}, but got {actual_fee}"
