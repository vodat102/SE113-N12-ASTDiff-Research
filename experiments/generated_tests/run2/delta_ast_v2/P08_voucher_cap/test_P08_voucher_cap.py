from target import voucher_discount


def test_voucher_discount_percent_exceeds_max_discount():
    room_charge = 100000
    kind = "PERCENT"
    value = 20
    max_discount = 15000
    expected_discount = 15000

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert (
        actual_discount == expected_discount
    ), "Percentage discount exceeding max_discount should be capped at max_discount."


def test_voucher_discount_fixed_kind_ignores_max_discount():
    room_charge = 100000
    kind = "FIXED"
    value = 25000
    max_discount = 15000
    expected_discount = 25000

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert (
        actual_discount == expected_discount
    ), "Fixed kind vouchers must completely ignore the max_discount parameter."
