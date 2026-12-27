from target import calc_refund


def test_calc_refund_above_upper_bound():
    deposit_paid = 1000
    hours_left = 24
    expected_refund = 1000
    assert calc_refund(deposit_paid, hours_left) == expected_refund, "Refund should be 100 percent when hours_left is 24 or more"


def test_calc_refund_boundary_at_twelve_hours():
    deposit_paid = 1000
    hours_left = 12
    expected_refund = 500
    assert calc_refund(deposit_paid, hours_left) == expected_refund, "Refund should be 50 percent at the 12-hour boundary under the new code"


def test_calc_refund_below_lower_bound():
    deposit_paid = 1000
    hours_left = 11
    expected_refund = 0
    assert calc_refund(deposit_paid, hours_left) == expected_refund, "Refund should be 0 percent when hours_left is less than 12"
