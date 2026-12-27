from target import calc_refund


def test_calc_refund_boundary_twelve_hours():
    deposit_paid = 1000
    hours_left = 12
    expected_refund = 500
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected {expected_refund} for 12 hours left at 50% refund, but got {actual_refund}"


def test_calc_refund_stable_twenty_four_hours():
    deposit_paid = 1000
    hours_left = 24
    expected_refund = 1000
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected {expected_refund} for 24 hours left at 100% refund, but got {actual_refund}"


def test_calc_refund_stable_below_twelve_hours():
    deposit_paid = 1000
    hours_left = 6
    expected_refund = 0
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected {expected_refund} for 6 hours left at 0% refund, but got {actual_refund}"
