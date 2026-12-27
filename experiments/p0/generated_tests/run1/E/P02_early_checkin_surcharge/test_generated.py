from target import early_checkin_fee


def test_early_checkin_fee_standard_time():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 0

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected fee for standard check-in at {hour}:00 to be {expected_fee}, but got {actual_fee}"


def test_early_checkin_fee_boundary_six_am():
    nightly_rate = 200
    hour = 6
    minute = 0
    expected_fee = 100

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected fee for boundary check-in at {hour}:00 to be {expected_fee}, but got {actual_fee}"


def test_early_checkin_fee_very_early_morning():
    nightly_rate = 200
    hour = 5
    minute = 59
    expected_fee = 200

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected fee for very early check-in at {hour}:{minute} to be {expected_fee}, but got {actual_fee}"
