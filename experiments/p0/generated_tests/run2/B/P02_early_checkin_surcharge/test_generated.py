from target import early_checkin_fee


def test_early_checkin_fee_after_fourteen_hours():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 0

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert (
        actual_fee == expected_fee
    ), f"Expected fee for check-in at {hour}:{minute} to be {expected_fee}, but got {actual_fee}"


def test_early_checkin_fee_boundary_twelve_hours():
    nightly_rate = 200
    hour = 12
    minute = 0
    expected_fee = 60

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert (
        actual_fee == expected_fee
    ), f"Expected fee for check-in at {hour}:{minute} to be {expected_fee}, but got {actual_fee}"


def test_early_checkin_fee_stable_early_morning():
    nightly_rate = 200
    hour = 5
    minute = 0
    expected_fee = 200

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert (
        actual_fee == expected_fee
    ), f"Expected fee for check-in at {hour}:{minute} to be {expected_fee}, but got {actual_fee}"
