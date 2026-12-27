from target import late_checkout_fee


def test_late_checkout_fee_stable_before_threshold():
    # Stable case: 11:59 AM, well before the 12:00 PM threshold
    fee = late_checkout_fee(nightly_rate=200, hour=11, minute=59)
    assert fee == 0


def test_late_checkout_fee_boundary_exact_noon():
    # Boundary case: exactly 12:00 PM, now included in the free tier (0 fee)
    fee = late_checkout_fee(nightly_rate=200, hour=12, minute=0)
    assert fee == 0


def test_late_checkout_fee_stable_after_threshold():
    # Stable case: 12:01 PM, just after the 12:00 PM threshold (30% of 200 = 60)
    fee = late_checkout_fee(nightly_rate=200, hour=12, minute=1)
    assert fee == 60
