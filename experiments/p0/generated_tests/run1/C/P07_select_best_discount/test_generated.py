from target import select_best_discount


def test_select_best_discount_voucher_strictly_greater():
    vip_discount = 10
    voucher_discount = 15

    expected_discount_type = "VOUCHER"
    expected_amount = 15

    result = select_best_discount(vip_discount, voucher_discount)

    assert result == (
        expected_discount_type,
        expected_amount,
    ), "Should select voucher when voucher discount is strictly greater than VIP discount"


def test_select_best_discount_boundary_equal():
    vip_discount = 20
    voucher_discount = 20

    expected_discount_type = "VIP"
    expected_amount = 20

    result = select_best_discount(vip_discount, voucher_discount)

    assert result == (
        expected_discount_type,
        expected_amount,
    ), "Should select VIP when voucher discount equals VIP discount due to strict inequality in after code"


def test_select_best_discount_stable_vip_greater():
    vip_discount = 25
    voucher_discount = 10

    expected_discount_type = "VIP"
    expected_amount = 25

    result = select_best_discount(vip_discount, voucher_discount)

    assert result == (
        expected_discount_type,
        expected_amount,
    ), "Should select VIP when VIP discount is greater than voucher discount"
