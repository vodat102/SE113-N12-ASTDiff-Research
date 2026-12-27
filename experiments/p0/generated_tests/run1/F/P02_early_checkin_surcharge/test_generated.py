from target import early_checkin_fee


def test_early_checkin_fee_very_early_morning():
    nightly_rate = 100
    hour = 5
    minute = 59
    expected_fee = 100
    
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    
    assert actual_fee == expected_fee, f"Expected fee of {expected_fee} for 5:59 AM check-in, but got {actual_fee}"


def test_early_checkin_fee_early_morning_boundary():
    nightly_rate = 100
    hour = 6
    minute = 0
    expected_fee = 50
    
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    
    assert actual_fee == expected_fee, f"Expected fee of {expected_fee} for 6:00 AM check-in boundary, but got {actual_fee}"


def test_early_checkin_fee_standard_time():
    nightly_rate = 100
    hour = 14
    minute = 0
    expected_fee = 0
    
    actual_fee = early_checkin_fee(nightly_rate, hour, minute)
    
    assert actual_fee == expected_fee, f"Expected fee of {expected_fee} for standard 2:00 PM check-in, but got {actual_fee}"
