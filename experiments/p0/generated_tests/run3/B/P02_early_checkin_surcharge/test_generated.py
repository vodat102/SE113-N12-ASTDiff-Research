from target import early_checkin_fee


def test_early_checkin_fee_after_fourteen_hours():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 0

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected check-in at 14:00 to have a fee of {expected_fee}, but got {actual_fee}"


def test_early_checkin_fee_at_twelve_hours_boundary():
    nightly_rate = 300
    hour = 12
    minute = 0
    expected_fee = 90

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected boundary check-in at 12:00 to have a fee of {expected_fee}, but got {actual_fee}"


def test_early_checkin_fee_before_six_hours_new_branch():
    nightly_rate = 150
    hour = 5
    minute = 59
    expected_fee = 150

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected check-in before 06:00 to have the full nightly rate fee of {expected_fee}, but got {actual_fee}"
