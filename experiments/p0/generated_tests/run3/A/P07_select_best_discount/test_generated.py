from target import select_best_discount


def test_select_best_discount_voucher_greater():
    vip_discount = 10.0
    voucher_discount = 15.0
    expected_result = ("VOUCHER", voucher_discount)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_select_best_discount_boundary_equal():
    vip_discount = 20.0
    voucher_discount = 20.0
    expected_result = ("VIP", vip_discount)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_select_best_discount_stable_vip_greater():
    vip_discount = 25.0
    voucher_discount = 10.0
    expected_result = ("VIP", vip_discount)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"
