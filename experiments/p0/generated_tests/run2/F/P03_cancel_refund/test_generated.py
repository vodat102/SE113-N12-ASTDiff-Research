from target import calc_refund


def test_calc_refund_mid_tier_boundary_behavior():
    deposit_paid = 1000
    hours_left = 15
    expected_refund = 500

    actual_refund = calc_refund(deposit_paid, hours_left)

    assert actual_refund == expected_refund, f"Expected mid-tier refund of {expected_refund} for 15 hours left, but got {actual_refund}"


def test_calc_refund_stable_full_refund_behavior():
    deposit_paid = 1000
    hours_left = 25
    expected_refund = 1000

    actual_refund = calc_refund(deposit_paid, hours_left)

    assert actual_refund == expected_refund, f"Expected full refund of {expected_refund} for 25 hours left, but got {actual_refund}"


def test_calc_refund_stable_no_refund_behavior():
    deposit_paid = 1000
    hours_left = 5
    expected_refund = 0

    actual_refund = calc_refund(deposit_paid, hours_left)

    assert actual_refund == expected_refund, f"Expected no refund of {expected_refund} for 5 hours left, but got {actual_refund}"
