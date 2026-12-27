from target import select_best_discount


def test_select_best_discount_voucher_greater():
    voucher_greater_discount = 20
    vip_lower_discount = 10
    expected_result = ("VOUCHER", 20)
    actual_result = select_best_discount(
        vip_lower_discount, voucher_greater_discount
    )
    assert (
        actual_result == expected_result
    ), "Should select voucher when voucher discount is strictly greater than VIP discount"


def test_select_best_discount_boundary_equal():
    equal_discount = 15
    expected_result = ("VIP", 15)
    actual_result = select_best_discount(equal_discount, equal_discount)
    assert (
        actual_result == expected_result
    ), "Should select VIP on the boundary where voucher discount equals VIP discount"


def test_select_best_discount_stable_vip_greater():
    vip_greater_discount = 25
    voucher_lower_discount = 10
    expected_result = ("VIP", 25)
    actual_result = select_best_discount(
        vip_greater_discount, voucher_lower_discount
    )
    assert (
        actual_result == expected_result
    ), "Should select VIP when VIP discount is greater than voucher discount"
