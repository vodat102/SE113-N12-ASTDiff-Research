from target import calc_refund


def test_calc_refund_below_twelve_hours():
    deposit_paid = 1000
    hours_left = 11
    expected_refund = 0
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, "Refund should be zero when hours left are below twelve"


def test_calc_refund_twelve_hours_boundary():
    deposit_paid = 1000
    hours_left = 12
    expected_refund = 500
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, "Refund should be fifty percent at the twelve hour boundary"


def test_calc_refund_stable_twenty_four_hours():
    deposit_paid = 1000
    hours_left = 25
    expected_refund = 1000
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, "Refund should be one hundred percent when hours left are twenty four or more"
