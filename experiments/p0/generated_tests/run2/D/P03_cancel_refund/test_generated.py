from target import calc_refund


def test_calc_refund_hours_at_twelve_boundary():
    deposit_paid = 1000
    hours_left = 12
    expected_refund = 500
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected refund of {expected_refund} for boundary hours_left={hours_left}, got {actual_refund}"


def test_calc_refund_hours_above_twelve_stable():
    deposit_paid = 1000
    hours_left = 15
    expected_refund = 500
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected refund of {expected_refund} for stable hours_left={hours_left}, got {actual_refund}"


def test_calc_refund_hours_below_twelve_boundary():
    deposit_paid = 1000
    hours_left = 11
    expected_refund = 0
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected refund of {expected_refund} for boundary hours_left={hours_left}, got {actual_refund}"
