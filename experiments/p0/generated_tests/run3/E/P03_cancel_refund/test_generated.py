from target import calc_refund


def test_calc_refund_full_tier_stable():
    deposit_paid = 100000
    hours_left = 25
    expected_refund = 100000

    actual_refund = calc_refund(deposit_paid, hours_left)

    assert actual_refund == expected_refund, f"Expected {expected_refund}, got {actual_refund}"


def test_calc_refund_intermediate_tier_boundary():
    deposit_paid = 100000
    hours_left = 12
    expected_refund = 50000

    actual_refund = calc_refund(deposit_paid, hours_left)

    assert actual_refund == expected_refund, f"Expected {expected_refund}, got {actual_refund}"


def test_calc_refund_zero_tier_stable():
    deposit_paid = 100000
    hours_left = 6
    expected_refund = 0

    actual_refund = calc_refund(deposit_paid, hours_left)

    assert actual_refund == expected_refund, f"Expected {expected_refund}, got {actual_refund}"
