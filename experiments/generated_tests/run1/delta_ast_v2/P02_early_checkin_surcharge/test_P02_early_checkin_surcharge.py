from target import early_checkin_fee


def test_early_checkin_fee_at_boundary_05_59():
    nightly_rate = 10000
    actual_fee = early_checkin_fee(nightly_rate, hour=5, minute=59)
    expected_fee = 10000
    assert (
        actual_fee == expected_fee
    ), "Check-in at 05:59 should incur a 100% night rate surcharge."


def test_early_checkin_fee_unchanged_after_noon():
    nightly_rate = 10000
    actual_fee = early_checkin_fee(nightly_rate, hour=12, minute=0)
    expected_fee = 3000
    assert (
        actual_fee == expected_fee
    ), "Check-in at or after 12:00 PM should continue to return the 30% surcharge."
