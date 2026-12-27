from target import select_best_discount


def test_select_best_discount_voucher_preferred():
    vip_discount = 10
    voucher_discount = 15
    expected_result = ("VOUCHER", 15)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), "Expected voucher discount to be selected when strictly greater than VIP discount."


def test_select_best_discount_vip_preferred_stable():
    vip_discount = 15
    voucher_discount = 10
    expected_result = ("VIP", 15)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), "Expected VIP discount to be selected when strictly greater than voucher discount."


def test_select_best_discount_tie_boundary():
    vip_discount = 10
    voucher_discount = 10
    expected_result = ("VIP", 10)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), "Expected VIP discount to be selected on an exact tie under current behavior."
