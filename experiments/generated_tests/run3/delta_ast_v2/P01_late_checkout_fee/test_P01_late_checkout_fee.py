from target import late_checkout_fee


def test_late_checkout_fee_boundary_at_noon():
    nightly_rate = 10000
    hour = 12
    minute = 0
    expected_fee = 0
    
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    
    assert actual_fee == expected_fee, "Checking out at exactly 12:00 must incur no late fee under the new inclusive boundary condition"


def test_late_checkout_fee_unchanged_before_noon():
    nightly_rate = 10000
    hour = 11
    minute = 59
    expected_fee = 0
    
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    
    assert actual_fee == expected_fee, "Checking out before 12:00 must continue to return a zero late fee"
