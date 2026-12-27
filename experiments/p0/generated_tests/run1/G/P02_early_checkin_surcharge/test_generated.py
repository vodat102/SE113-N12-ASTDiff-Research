from target import early_checkin_fee


def test_early_checkin_fee_stable_standard_time():
    # 14:00 (2:00 PM) yields 0% fee (Free / Standard check-in)
    # Nightly rate of 100 * 0% = 0
    assert early_checkin_fee(100, 14, 0) == 0


def test_early_checkin_fee_boundary_early_morning():
    # Exactly 06:00 AM evaluates to 50% rate
    # Nightly rate of 100 * 50 / 100 = 50
    assert early_checkin_fee(100, 6, 0) == 50


def test_early_checkin_fee_boundary_very_early_morning():
    # 05:59 AM (one minute before 6:00 AM boundary) evaluates to 100% rate
    # Nightly rate of 100 * 100 / 100 = 100
    assert early_checkin_fee(100, 5, 59) == 100
