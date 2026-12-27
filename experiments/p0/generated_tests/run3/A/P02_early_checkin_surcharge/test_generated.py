from target import early_checkin_fee


def test_early_checkin_fee_boundary_after_fourteen_hours():
    nightly_rate = 200
    hour = 14
    minute = 0
    expected_fee = 0
    
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    
    assert actual_fee == expected_fee, f"Expected fee to be {expected_fee} for check-in at {hour}:{minute} with rate {nightly_rate}, but got {actual_fee}."


def test_early_checkin_fee_stable_between_twelve_and_fourteen_hours():
    nightly_rate = 100
    hour = 13
    minute = 30
    expected_fee = 30
    
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    
    assert actual_fee == expected_fee, f"Expected fee to be {expected_fee} for check-in at {hour}:{minute} with rate {nightly_rate}, but got {actual_fee}."


def test_early_checkin_fee_stable_extreme_early():
    nightly_rate = 150
    hour = 4
    minute = 0
    expected_fee = 150
    
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    
    assert actual_fee == expected_fee, f"Expected fee to be {expected_fee} for check-in at {hour}:{minute} with rate {nightly_rate}, but got {actual_fee}."
