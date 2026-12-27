from target import calc_refund


def test_calc_refund_above_upper_threshold():
    expected_full_refund = 100
    actual_refund = calc_refund(100, 24)
    assert actual_refund == expected_full_refund, "Refund should be 100 percent when hours_left is 24 or more."


def test_calc_refund_at_lower_boundary():
    expected_half_refund = 50
    actual_refund = calc_refund(100, 12)
    assert actual_refund == expected_half_refund, "Refund should be 50 percent at the boundary of 12 hours."


def test_calc_refund_below_threshold():
    expected_zero_refund = 0
    actual_refund = calc_refund(100, 11)
    assert actual_refund == expected_zero_refund, "Refund should be 0 percent when hours_left is below 12."
