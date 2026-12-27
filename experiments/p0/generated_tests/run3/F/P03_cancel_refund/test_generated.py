from target import calc_refund


def test_calc_refund_stable_full_refund():
    deposit_paid = 100000
    hours_left = 25
    expected_refund = 100000

    actual_refund = calc_refund(deposit_paid, hours_left)

    assert (
        actual_refund == expected_refund
    ), f"Expected full refund of {expected_refund}, but got {actual_refund}"


def test_calc_refund_boundary_intermediate_refund():
    deposit_paid = 100000
    hours_left = 18
    expected_refund = 50000

    actual_refund = calc_refund(deposit_paid, hours_left)

    assert (
        actual_refund == expected_refund
    ), f"Expected updated intermediate refund of {expected_refund}, but got {actual_refund}"


def test_calc_refund_boundary_zero_refund():
    deposit_paid = 100000
    hours_left = 6
    expected_refund = 0

    actual_refund = calc_refund(deposit_paid, hours_left)

    assert (
        actual_refund == expected_refund
    ), f"Expected zero refund of {expected_refund}, but got {actual_refund}"
