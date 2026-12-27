from target import late_checkout_fee


def test_late_checkout_fee_at_boundary_12_00():
    nightly_rate = 200
    hour = 12
    minute = 0
    expected_fee = 0
    fee = late_checkout_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, "Late checkout fee at exactly 12:00 should be 0 due to the <= boundary inclusion"


def test_late_checkout_fee_before_boundary_11_59():
    nightly_rate = 200
    hour = 11
    minute = 59
    expected_fee = 0
    fee = late_checkout_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, "Late checkout fee before 12:00 should be 0"


def test_late_checkout_fee_stable_case():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 60
    fee = late_checkout_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, "Late checkout fee at 14:00 should be 60 for a 200 nightly rate"
