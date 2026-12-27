from target import late_checkout_fee


def test_late_checkout_fee_boundary_exact_threshold():
    # Boundary case: Exact threshold of 12:00
    # After behavior: Evaluates as <= 12:00, falling into the zero-fee tier (fee = 0)
    assert late_checkout_fee(200, 12, 0) == 0


def test_late_checkout_fee_stable_minute_before():
    # Stable case: Minute-before threshold (11:59)
    # Both before and after treat this as belonging to the zero-fee tier (fee = 0)
    assert late_checkout_fee(200, 11, 59) == 0


def test_late_checkout_fee_stable_minute_after():
    # Stable case: Minute-after threshold (12:01)
    # Both before and after treat this as belonging to the second tier (fee = 60)
    assert late_checkout_fee(200, 12, 1) == 60
