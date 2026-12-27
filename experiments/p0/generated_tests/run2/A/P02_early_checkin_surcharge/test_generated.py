from target import early_checkin_fee


def test_early_checkin_fee_after_cutoff():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 0
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee for check-in at or after 14:00 to be {expected_fee}, but got {actual_fee}"


def test_early_checkin_fee_boundary_twelve_hours():
    nightly_rate = 100
    hour = 12
    minute = 0
    expected_fee = 30
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected boundary fee for check-in at 12:00 to be {expected_fee}, but got {actual_fee}"


def test_early_checkin_fee_stable_middle_tier():
    nightly_rate = 150
    hour = 10
    minute = 30
    expected_fee = 75
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected stable fee for check-in at 10:30 to be {expected_fee}, but got {actual_fee}"
