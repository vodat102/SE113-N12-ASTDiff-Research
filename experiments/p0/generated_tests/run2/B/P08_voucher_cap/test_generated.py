from target import voucher_discount


def test_voucher_discount_percent_with_max_discount_capping():
    room_charge = 1000
    kind = "PERCENT"
    value = 50
    max_discount = 200

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    expected_discount = 200
    assert actual_discount == expected_discount, f"Expected discount to be capped at max_discount of {expected_discount}, but got {actual_discount}."


def test_voucher_discount_percent_boundary_max_discount_none():
    room_charge = 1000
    kind = "PERCENT"
    value = 10
    max_discount = None

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    expected_discount = 100
    assert actual_discount == expected_discount, f"Expected percentage discount of {expected_discount} when max_discount is None, but got {actual_discount}."


def test_voucher_discount_stable_fixed_value():
    room_charge = 1000
    kind = "FIXED"
    value = 150
    max_discount = 50

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    expected_discount = 150
    assert actual_discount == expected_discount, f"Expected fixed discount of {expected_discount} unaffected by max_discount, but got {actual_discount}."
