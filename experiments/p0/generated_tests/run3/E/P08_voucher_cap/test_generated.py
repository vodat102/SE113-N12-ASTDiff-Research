from target import voucher_discount


def test_voucher_discount_percentage_below_cap():
    room_charge = 1000000
    kind = "PERCENT"
    value = 10
    max_discount = 200000
    expected_discount = 100000

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, (
        f"Expected percentage discount below cap to be {expected_discount}, "
        f"but got {actual_discount}"
    )


def test_voucher_discount_percentage_exceeding_cap():
    room_charge = 1000000
    kind = "PERCENT"
    value = 20
    max_discount = 100000
    expected_discount = 100000

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, (
        f"Expected percentage discount exceeding cap to be capped at {expected_discount}, "
        f"but got {actual_discount}"
    )


def test_voucher_discount_percentage_max_discount_none():
    room_charge = 1000000
    kind = "PERCENT"
    value = 20
    max_discount = None
    expected_discount = 200000

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, (
        f"Expected percentage discount with no max_discount to be {expected_discount}, "
        f"but got {actual_discount}"
    )
