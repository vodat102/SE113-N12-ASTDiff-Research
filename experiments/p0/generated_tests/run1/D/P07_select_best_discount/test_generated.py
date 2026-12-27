from target import select_best_discount


def test_select_best_discount_voucher_preferred():
    vip_discount = 10
    voucher_discount = 20
    expected_result = ("VOUCHER", voucher_discount)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected voucher to be selected when it is strictly greater, got {actual_result}"


def test_select_best_discount_boundary_equal():
    vip_discount = 15
    voucher_discount = 15
    expected_result = ("VIP", vip_discount)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected VIP to be selected on equality boundary, got {actual_result}"


def test_select_best_discount_stable_vip_preferred():
    vip_discount = 25
    voucher_discount = 10
    expected_result = ("VIP", vip_discount)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected VIP to be selected when it is greater, got {actual_result}"
