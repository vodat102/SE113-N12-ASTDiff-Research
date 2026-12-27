from target import select_best_discount


def test_select_best_discount_voucher_higher():
    vip_discount = 10.0
    voucher_discount = 15.0
    expected_result = ("VOUCHER", 15.0)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), f"Expected voucher to be selected when it is strictly greater, but got {actual_result}"


def test_select_best_discount_boundary_equal():
    vip_discount = 20.0
    voucher_discount = 20.0
    expected_result = ("VIP", 20.0)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), f"Expected VIP to be selected on boundary equality, but got {actual_result}"


def test_select_best_discount_stable_vip_higher():
    vip_discount = 25.0
    voucher_discount = 10.0
    expected_result = ("VIP", 25.0)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), f"Expected VIP to be selected when it is strictly greater, but got {actual_result}"
