from target import voucher_discount


def test_voucher_discount_percent_capped_by_max_discount():
    room_charge = 1000000
    kind = "PERCENT"
    value = 20
    max_discount = 100000
    expected_discount = 100000

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, (
        f"Expected percentage discount of {room_charge} at {value}% to be capped by max_discount {max_discount} "
        f"resulting in {expected_discount}, but got {actual_discount}."
    )


def test_voucher_discount_percent_stable_below_max_discount():
    room_charge = 1000000
    kind = "PERCENT"
    value = 20
    max_discount = 300000
    expected_discount = 200000

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, (
        f"Expected percentage discount of {room_charge} at {value}% to remain {expected_discount} "
        f"when max_discount {max_discount} is higher, but got {actual_discount}."
    )


def test_voucher_discount_non_percent_ignores_max_discount():
    room_charge = 1000000
    kind = "FIXED"
    value = 150000
    max_discount = 100000
    expected_discount = 150000

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, (
        f"Expected non-PERCENT voucher of kind {kind} with value {value} to ignore max_discount {max_discount} "
        f"and return {expected_discount}, but got {actual_discount}."
    )
