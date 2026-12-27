from target import early_checkin_fee

def test_early_checkin_fee_very_early_boundary():
    nightly_rate = 200
    expected_fee = 200
    fee = early_checkin_fee(nightly_rate, 5, 59)
    assert fee == expected_fee, f"Expected fee of {expected_fee} for 05:59 check-in, but got {fee}"

def test_early_checkin_fee_stable_tier():
    nightly_rate = 200
    expected_fee = 100
    fee = early_checkin_fee(nightly_rate, 10, 0)
    assert fee == expected_fee, f"Expected fee of {expected_fee} for 10:00 check-in, but got {fee}"

def test_early_checkin_fee_standard_rate():
    nightly_rate = 200
    expected_fee = 0
    fee = early_checkin_fee(nightly_rate, 14, 0)
    assert fee == expected_fee, f"Expected fee of {expected_fee} for 14:00 check-in, but got {fee}"
