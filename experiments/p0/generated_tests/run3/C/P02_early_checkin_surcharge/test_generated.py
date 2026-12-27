from target import early_checkin_fee


def test_early_checkin_fee_after_fourteen_hours():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 0

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected fee {expected_fee} for check-in at 14:00, but got {actual_fee}"


def test_early_checkin_fee_boundary_six_hours():
    nightly_rate = 200
    hour = 6
    minute = 0
    expected_fee = 100

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected fee {expected_fee} for boundary check-in at 06:00, but got {actual_fee}"


def test_early_checkin_fee_before_six_hours():
    nightly_rate = 200
    hour = 5
    minute = 59
    expected_fee = 200

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected fee {expected_fee} for check-in at 05:59, but got {actual_fee}"
