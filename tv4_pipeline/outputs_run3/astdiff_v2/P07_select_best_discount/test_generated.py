from target import select_best_discount


def test_select_best_discount_equal_values_favors_vip():
    vip_discount = 10
    voucher_discount = 10
    expected_result = ("VIP", 10)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), "Equal discount values must favor the VIP discount over the voucher."


def test_select_best_discount_voucher_strictly_greater():
    vip_discount = 10
    voucher_discount = 15
    expected_result = ("VOUCHER", 15)

    actual_result = select_best_discount(vip_discount, voucher_discount)

    assert (
        actual_result == expected_result
    ), "A strictly greater voucher discount must be selected."
