from target import early_checkin_fee


def test_early_checkin_fee_boundary_new_branch():
    nightly_rate = 200
    hour = 6
    minute = 0
    expected_fee = 100
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    assert (
        actual_fee == expected_fee
    ), f"Expected fee of {expected_fee} for check-in at boundary {hour}:{minute:02d}, but got {actual_fee}"


def test_early_checkin_fee_stable_case_zero_fee():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 0
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    assert (
        actual_fee == expected_fee
    ), f"Expected fee of {expected_fee} for standard check-in at {hour}:{minute:02d}, but got {actual_fee}"


def test_early_checkin_fee_stable_case_medium_fee():
    nightly_rate = 200
    hour = 12
    minute = 30
    expected_fee = 60
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    assert (
        actual_fee == expected_fee
    ), f"Expected fee of {expected_fee} for early check-in at {hour}:{minute:02d}, but got {actual_fee}"
