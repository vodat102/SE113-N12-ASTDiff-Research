from target import early_checkin_fee


def test_early_checkin_fee_boundary_six_am():
    # 6:00 AM boundary case: evaluates to the 50% tier ($50 for $100 rate)
    assert early_checkin_fee(100, 6, 0) == 50


def test_early_checkin_fee_boundary_before_six_am():
    # 5:59 AM boundary case: crosses below the 6:00 AM threshold into the 100% tier ($100 for $100 rate)
    assert early_checkin_fee(100, 5, 59) == 100


def test_early_checkin_fee_stable_afternoon():
    # Stable case: check-ins at or after 2:00 PM return a 0% fee ($0)
    assert early_checkin_fee(100, 14, 0) == 0
