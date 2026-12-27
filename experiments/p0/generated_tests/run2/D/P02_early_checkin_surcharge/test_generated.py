from target import early_checkin_fee


def test_early_checkin_fee_boundary_new_tier():
    nightly_rate = 200
    hour = 6
    minute = 0
    expected_fee = 100
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee {expected_fee} for hour {hour}, got {actual_fee}"


def test_early_checkin_fee_stable_case():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 0
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee {expected_fee} for hour {hour}, got {actual_fee}"


def test_early_checkin_fee_early_morning_tier():
    nightly_rate = 300
    hour = 5
    minute = 59
    expected_fee = 300
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected fee {expected_fee} for hour {hour}, got {actual_fee}"
