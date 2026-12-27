from target import calc_refund


def test_calc_refund_below_twelve_hours():
    deposit_paid = 1000
    hours_left = 11
    expected_refund = 0
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected refund for {hours_left} hours left should be {expected_refund}, got {actual_refund}"


def test_calc_refund_at_twelve_hours_boundary():
    deposit_paid = 1000
    hours_left = 12
    expected_refund = 500
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected refund for boundary {hours_left} hours left should be {expected_refund}, got {actual_refund}"


def test_calc_refund_stable_twenty_four_hours():
    deposit_paid = 1000
    hours_left = 24
    expected_refund = 1000
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected refund for stable case {hours_left} hours left should be {expected_refund}, got {actual_refund}"
