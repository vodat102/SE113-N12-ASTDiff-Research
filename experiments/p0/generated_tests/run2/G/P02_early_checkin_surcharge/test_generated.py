from target import early_checkin_fee


def test_early_checkin_fee_stable():
    # Stable case: check-in between 06:00 and 11:59 incurs a 50% rate.
    # nightly_rate = 200, 50% fee = 100.
    assert early_checkin_fee(200, 10, 0) == 100


def test_early_checkin_fee_boundary_exact_six():
    # Boundary case: exactly 06:00 falls into the 50% rate tier.
    # nightly_rate = 200, 50% fee = 100.
    assert early_checkin_fee(200, 6, 0) == 100


def test_early_checkin_fee_boundary_one_minute_before_six():
    # Boundary case: 05:59 falls into the new 100% rate tier.
    # nightly_rate = 200, 100% fee = 200.
    assert early_checkin_fee(200, 5, 59) == 200
