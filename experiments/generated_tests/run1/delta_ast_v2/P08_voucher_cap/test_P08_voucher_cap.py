from target import voucher_discount


def test_voucher_discount_percent_exceeds_max_discount():
    room_charge = 1000000
    kind = "PERCENT"
    value = 20
    max_discount = 150000
    expected_discount = 150000

    actual_discount = voucher_discount(
        room_charge, kind, value, max_discount=max_discount
    )

    assert (
        actual_discount == expected_discount
    ), "Percentage discount exceeding max_discount should be capped at max_discount."


def test_voucher_discount_fixed_ignores_max_discount():
    room_charge = 1000000
    kind = "FIXED"
    value = 200000
    max_discount = 150000
    expected_discount = 200000

    actual_discount = voucher_discount(
        room_charge, kind, value, max_discount=max_discount
    )

    assert (
        actual_discount == expected_discount
    ), "Fixed discount vouchers must ignore the max_discount parameter entirely."
