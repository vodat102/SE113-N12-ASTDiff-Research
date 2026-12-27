from target import select_best_discount


def test_select_best_discount_equal_discounts_boundary():
    vip_discount = 10
    voucher_discount = 10
    expected_result = ("VIP", 10)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), f"Expected equal discounts to prioritize VIP, but got {actual_result}"


def test_select_best_discount_voucher_higher_stable():
    vip_discount = 10
    voucher_discount = 15
    expected_result = ("VOUCHER", 15)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), f"Expected higher voucher discount to be selected, but got {actual_result}"


def test_select_best_discount_vip_higher_stable():
    vip_discount = 15
    voucher_discount = 10
    expected_result = ("VIP", 15)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), f"Expected higher VIP discount to be selected, but got {actual_result}"
