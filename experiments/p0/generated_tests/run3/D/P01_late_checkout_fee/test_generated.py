from target import late_checkout_fee


def test_late_checkout_fee_boundary_case():
    nightly_rate = 200
    hour = 12
    minute = 0
    expected_fee = 0
    fee = late_checkout_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, "Boundary check at 12:00 should yield zero fee under current behavior."


def test_late_checkout_fee_stable_case_early():
    nightly_rate = 200
    hour = 10
    minute = 0
    expected_fee = 0
    fee = late_checkout_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, "Early checkout should always yield zero fee."


def test_late_checkout_fee_stable_case_late():
    nightly_rate = 200
    hour = 16
    minute = 0
    expected_fee = 100
    fee = late_checkout_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, "Late checkout in the 15:00-18:00 bracket should apply the 50 percent rate."
