from target import calc_refund


def test_calc_refund_intermediate_tier_new_percentage():
    deposit_paid = 1000000
    hours_left = 18
    expected_refund = 500000

    actual_refund = calc_refund(deposit_paid, hours_left)

    assert (
        actual_refund == expected_refund
    ), f"Expected refund of {expected_refund} for {hours_left} hours left, but got {actual_refund}"


def test_calc_refund_unchanged_full_refund():
    deposit_paid = 1000000
    hours_left = 24
    expected_refund = 1000000

    actual_refund = calc_refund(deposit_paid, hours_left)

    assert (
        actual_refund == expected_refund
    ), f"Expected full refund of {expected_refund} for {hours_left} hours left, but got {actual_refund}"
