from target import select_best_discount


def test_select_best_discount_voucher_preferred():
    vip_discount = 10
    voucher_discount = 20
    expected_result = ("VOUCHER", 20)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_select_best_discount_boundary():
    vip_discount = 15
    voucher_discount = 15
    expected_result = ("VIP", 15)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_select_best_discount_stable():
    vip_discount = 25
    voucher_discount = 10
    expected_result = ("VIP", 25)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"
