from target import early_checkin_fee


def test_early_checkin_fee_at_06_00_returns_50_percent_surcharge():
    nightly_rate = 100.0
    hour = 6
    minute = 0
    expected_fee = 50.0

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert (
        actual_fee == expected_fee
    ), "Check-in at exactly 06:00 should result in a 50% surcharge of 50.0 under the new BR-10 tiered structure."


def test_early_checkin_fee_at_14_00_returns_zero_surcharge():
    nightly_rate = 200.0
    hour = 14
    minute = 0
    expected_fee = 0.0

    actual_fee = early_checkin_fee(nightly_rate, hour, minute)

    assert (
        actual_fee == expected_fee
    ), "Check-in at or after 14:00 should result in a 0% surcharge (unchanged behavior)."
