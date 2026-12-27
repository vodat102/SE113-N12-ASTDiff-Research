from target import early_checkin_fee


def test_early_checkin_fee_after_cutoff():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 0
    result = early_checkin_fee(nightly_rate, hour, minute)
    assert result == expected_fee, f"Expected fee {expected_fee} for check-in at or after 14:00, but got {result}"


def test_early_checkin_fee_boundary_noon():
    nightly_rate = 150
    hour = 12
    minute = 0
    expected_fee = 45
    result = early_checkin_fee(nightly_rate, hour, minute)
    assert result == expected_fee, f"Expected fee {expected_fee} for boundary check-in at 12:00, but got {result}"


def test_early_checkin_fee_stable_early_morning():
    nightly_rate = 100
    hour = 4
    minute = 30
    expected_fee = 100
    result = early_checkin_fee(nightly_rate, hour, minute)
    assert result == expected_fee, f"Expected fee {expected_fee} for very early check-in at 04:30, but got {result}"
