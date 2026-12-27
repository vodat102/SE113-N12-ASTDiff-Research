from target import select_best_discount


def test_select_best_discount_voucher_preferred():
    vip_discount = 10
    voucher_discount = 15
    expected_result = ("VOUCHER", 15)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected {expected_result}, got {actual_result}"


def test_select_best_discount_boundary_equal():
    vip_discount = 10
    voucher_discount = 10
    expected_result = ("VIP", 10)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected {expected_result}, got {actual_result}"


def test_select_best_discount_stable_vip():
    vip_discount = 20
    voucher_discount = 10
    expected_result = ("VIP", 20)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected {expected_result}, got {actual_result}"
