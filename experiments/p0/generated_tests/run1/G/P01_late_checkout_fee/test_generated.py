from target import late_checkout_fee


def test_late_checkout_fee_exact_boundary():
    # Exactly at the 12:00 threshold (Boundary case)
    assert late_checkout_fee(200, 12, 0) == 0


def test_late_checkout_fee_just_before():
    # Just before the 12:00 threshold (Stable case)
    assert late_checkout_fee(200, 11, 59) == 0


def test_late_checkout_fee_just_after():
    # Just after the 12:00 threshold (Stable case)
    assert late_checkout_fee(200, 12, 1) == 60
