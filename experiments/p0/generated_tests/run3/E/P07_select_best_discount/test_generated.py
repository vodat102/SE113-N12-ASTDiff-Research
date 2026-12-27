from target import select_best_discount


def test_select_best_discount_voucher_strictly_greater():
    vip_discount = 10
    voucher_discount = 15
    expected_result = ("VOUCHER", voucher_discount)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), f"Expected {expected_result} when voucher discount is strictly greater, but got {actual_result}"


def test_select_best_discount_vip_strictly_greater():
    vip_discount = 15
    voucher_discount = 10
    expected_result = ("VIP", vip_discount)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), f"Expected {expected_result} when VIP discount is strictly greater, but got {actual_result}"


def test_select_best_discount_boundary_exact_tie():
    vip_discount = 10
    voucher_discount = 10
    expected_result = ("VIP", vip_discount)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), f"Expected {expected_result} on exact tie boundary condition under current behavior, but got {actual_result}"
