from target import select_best_discount


def test_select_best_discount_voucher_greater():
    expected_source = "VOUCHER"
    expected_value = 20
    actual = select_best_discount(vip_discount=10, voucher_discount=20)
    assert actual == (expected_source, expected_value), "Should select voucher when voucher discount is strictly greater"


def test_select_best_discount_boundary_equal():
    expected_source = "VIP"
    expected_value = 10
    actual = select_best_discount(vip_discount=10, voucher_discount=10)
    assert actual == (expected_source, expected_value), "Should select VIP on the boundary when both discounts are equal"


def test_select_best_discount_stable_vip_greater():
    expected_source = "VIP"
    expected_value = 30
    actual = select_best_discount(vip_discount=30, voucher_discount=10)
    assert actual == (expected_source, expected_value), "Should select VIP when VIP discount is strictly greater"
