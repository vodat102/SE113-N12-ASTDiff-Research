from target import early_checkin_fee


def test_early_checkin_fee_boundary_new_tier():
    nightly_rate = 200
    hour = 6
    minute = 0
    expected_fee = 100
    result = early_checkin_fee(nightly_rate, hour, minute)
    assert result == expected_fee, f"Expected fee {expected_fee} for check-in at {hour}:{minute:02d} with nightly rate {nightly_rate}, but got {result}"


def test_early_checkin_fee_stable_standard_tier():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 0
    result = early_checkin_fee(nightly_rate, hour, minute)
    assert result == expected_fee, f"Expected fee {expected_fee} for check-in at {hour}:{minute:02d} with nightly rate {nightly_rate}, but got {result}"


def test_early_checkin_fee_early_morning_tier():
    nightly_rate = 200
    hour = 5
    minute = 59
    expected_fee = 200
    result = early_checkin_fee(nightly_rate, hour, minute)
    assert result == expected_fee, f"Expected fee {expected_fee} for check-in at {hour}:{minute:02d} with nightly rate {nightly_rate}, but got {result}"
