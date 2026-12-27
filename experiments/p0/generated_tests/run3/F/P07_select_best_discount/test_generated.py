from target import select_best_discount


def test_select_best_discount_voucher_greater():
    vip_discount = 10
    voucher_discount = 15
    expected_result = "voucher"

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected {expected_result} when voucher discount is greater, but got {actual_result}."


def test_select_best_discount_vip_greater():
    vip_discount = 15
    voucher_discount = 10
    expected_result = "vip"

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected {expected_result} when VIP discount is greater, but got {actual_result}."


def test_select_best_discount_exact_tie():
    vip_discount = 10
    voucher_discount = 10
    expected_result = "vip"

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected {expected_result} on an exact tie between discounts, but got {actual_result}."
