from target import early_checkin_fee


def test_early_checkin_fee_stable_afternoon():
    nightly_rate = 100
    expected_fee = 0
    actual_fee = early_checkin_fee(nightly_rate, 14, 0)
    assert actual_fee == expected_fee, "Check-in at or after 2:00 PM should yield no fee"


def test_early_checkin_fee_boundary_six_am():
    nightly_rate = 100
    expected_fee = 50
    actual_fee = early_checkin_fee(nightly_rate, 6, 0)
    assert actual_fee == expected_fee, "Check-in exactly at 6:00 AM should remain at the 50 percent tier"


def test_early_checkin_fee_boundary_before_six_am():
    nightly_rate = 100
    expected_fee = 100
    actual_fee = early_checkin_fee(nightly_rate, 5, 59)
    assert actual_fee == expected_fee, "Check-in at 5:59 AM should cross into the new 100 percent tier"
