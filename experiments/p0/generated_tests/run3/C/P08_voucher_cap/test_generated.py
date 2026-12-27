from target import voucher_discount


def test_voucher_discount_percent_below_max():
    room_charge = 1000
    kind = "PERCENT"
    value = 10
    max_discount = 200

    actual = voucher_discount(room_charge, kind, value, max_discount)

    expected = 100
    assert actual == expected, f"Expected discount {expected}, but got {actual}"


def test_voucher_discount_percent_at_max_boundary():
    room_charge = 1000
    kind = "PERCENT"
    value = 20
    max_discount = 150

    actual = voucher_discount(room_charge, kind, value, max_discount)

    expected = 150
    assert actual == expected, f"Expected discount capped at max {expected}, but got {actual}"


def test_voucher_discount_percent_above_max():
    room_charge = 1000
    kind = "PERCENT"
    value = 30
    max_discount = 200

    actual = voucher_discount(room_charge, kind, value, max_discount)

    expected = 200
    assert actual == expected, f"Expected discount capped at max {expected}, but got {actual}"
