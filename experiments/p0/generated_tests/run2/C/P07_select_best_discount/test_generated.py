from target import select_best_discount


def test_select_best_discount_voucher_strictly_greater():
    vip_discount = 10.0
    voucher_discount = 15.0
    expected_result = ("VOUCHER", 15.0)

    result = select_best_discount(vip_discount, voucher_discount)

    assert result == expected_result, f"Expected {expected_result}, but got {result}"


def test_select_best_discount_boundary_equal():
    vip_discount = 10.0
    voucher_discount = 10.0
    expected_result = ("VIP", 10.0)

    result = select_best_discount(vip_discount, voucher_discount)

    assert result == expected_result, f"Expected {expected_result}, but got {result}"


def test_select_best_discount_stable_vip_greater():
    vip_discount = 20.0
    voucher_discount = 10.0
    expected_result = ("VIP", 20.0)

    result = select_best_discount(vip_discount, voucher_discount)

    assert result == expected_result, f"Expected {expected_result}, but got {result}"
