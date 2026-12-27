from target import select_best_discount


def test_select_best_discount_voucher_higher():
    expected_source = "VOUCHER"
    expected_discount = 20
    result = select_best_discount(10, 20)
    assert result == (expected_source, expected_discount), "Should select voucher when voucher discount is strictly greater than VIP discount"


def test_select_best_discount_boundary_equal():
    expected_source = "VIP"
    expected_discount = 15
    result = select_best_discount(15, 15)
    assert result == (expected_source, expected_discount), "Should select VIP on the boundary when voucher discount equals VIP discount"


def test_select_best_discount_stable_vip_higher():
    expected_source = "VIP"
    expected_discount = 30
    result = select_best_discount(30, 10)
    assert result == (expected_source, expected_discount), "Should select VIP when VIP discount is greater than voucher discount"
