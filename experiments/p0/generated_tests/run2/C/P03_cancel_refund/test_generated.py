from target import calc_refund


def test_calc_refund_boundary_twelve_hours():
    deposit_paid = 1000
    hours_left = 12
    expected_refund = 500
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected {expected_refund} for 12 hours left under after code, but got {actual_refund}"


def test_calc_refund_stable_twenty_four_hours():
    deposit_paid = 1000
    hours_left = 24
    expected_refund = 1000
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected {expected_refund} for 24 hours left, but got {actual_refund}"


def test_calc_refund_stable_less_than_twelve_hours():
    deposit_paid = 1000
    hours_left = 6
    expected_refund = 0
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected {expected_refund} for 6 hours left, but got {actual_refund}"
