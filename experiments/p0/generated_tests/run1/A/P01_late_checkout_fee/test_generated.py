from target import late_checkout_fee

def test_late_checkout_fee_stable():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 60
    assert late_checkout_fee(nightly_rate, hour, minute) == expected_fee, "Fee should be 60 for 14:00 with a nightly rate of 200"

def test_late_checkout_fee_boundary_noon():
    nightly_rate = 150
    hour = 12
    minute = 0
    expected_fee = 0
    assert late_checkout_fee(nightly_rate, hour, minute) == expected_fee, "Fee should be 0 at exactly 12:00"

def test_late_checkout_fee_boundary_fifteen():
    nightly_rate = 100
    hour = 15
    minute = 0
    expected_fee = 30
    assert late_checkout_fee(nightly_rate, hour, minute) == expected_fee, "Fee should be 30 at exactly 15:00"
