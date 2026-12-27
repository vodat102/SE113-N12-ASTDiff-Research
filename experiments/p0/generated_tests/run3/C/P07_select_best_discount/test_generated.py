from target import select_best_discount


def test_select_best_discount_voucher_greater():
    vip_discount = 10
    voucher_discount = 20
    expected_result = ("VOUCHER", 20)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), f"Expected {expected_result} when voucher discount is greater, but got {actual_result}."


def test_select_best_discount_boundary_equal():
    vip_discount = 15
    voucher_discount = 15
    expected_result = ("VIP", 15)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), f"Expected {expected_result} at boundary where discounts are equal (after code change), but got {actual_result}."


def test_select_best_discount_stable_vip_greater():
    vip_discount = 30
    voucher_discount = 10
    expected_result = ("VIP", 30)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), f"Expected {expected_result} when VIP discount is greater, but got {actual_result}."
