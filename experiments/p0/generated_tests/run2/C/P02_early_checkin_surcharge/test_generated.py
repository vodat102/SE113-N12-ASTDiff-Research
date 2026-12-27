from target import early_checkin_fee


def test_early_checkin_fee_after_fourteen_hours():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 0
    fee = early_checkin_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, "Check-in at or after 14:00 should incur zero fee"


def test_early_checkin_fee_boundary_six_hours():
    nightly_rate = 200
    hour = 6
    minute = 0
    expected_fee = 100
    fee = early_checkin_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, "Check-in exactly at the 6:00 boundary should incur 50 percent fee"


def test_early_checkin_fee_before_six_hours():
    nightly_rate = 200
    hour = 5
    minute = 59
    expected_fee = 200
    fee = early_checkin_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, "Check-in before 6:00 should incur 100 percent fee"
