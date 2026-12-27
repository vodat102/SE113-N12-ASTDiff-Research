from target import calc_refund


def test_calc_refund_mid_tier_boundary_behavior():
    deposit_paid = 1000
    hours_left = 12
    expected_refund = 500
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected mid-tier boundary refund of {expected_refund}, but got {actual_refund}"


def test_calc_refund_full_refund_stable_behavior():
    deposit_paid = 1000
    hours_left = 25
    expected_refund = 1000
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected full refund of {expected_refund}, but got {actual_refund}"


def test_calc_refund_no_refund_stable_behavior():
    deposit_paid = 1000
    hours_left = 5
    expected_refund = 0
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected no refund of {expected_refund}, but got {actual_refund}"
