import pytest
from target import early_checkin_fee


def test_early_checkin_fee_after_fourteen_hours():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 0

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected fee {expected_fee} for check-in at {hour}:{minute} with nightly rate {nightly_rate}, but got {actual_fee}."


def test_early_checkin_fee_boundary_six_hours():
    nightly_rate = 300
    hour = 6
    minute = 0
    expected_fee = 150

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected fee {expected_fee} for boundary check-in at {hour}:{minute} with nightly rate {nightly_rate}, but got {actual_fee}."


def test_early_checkin_fee_before_six_hours():
    nightly_rate = 150
    hour = 5
    minute = 59
    expected_fee = 150

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert actual_fee == expected_fee, f"Expected fee {expected_fee} for early check-in at {hour}:{minute} with nightly rate {nightly_rate}, but got {actual_fee}."
