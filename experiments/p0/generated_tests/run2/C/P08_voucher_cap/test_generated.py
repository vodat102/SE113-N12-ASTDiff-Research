from target import voucher_discount


def test_voucher_discount_percent_below_max_discount():
    room_charge = 1000
    kind = "PERCENT"
    value = 10
    max_discount = 200

    expected_discount = 100
    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, f"Expected discount of {expected_discount}, but got {actual_discount}"


def test_voucher_discount_percent_at_max_discount_boundary():
    room_charge = 1000
    kind = "PERCENT"
    value = 20
    max_discount = 150

    expected_discount = 150
    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, f"Expected discount capped at {expected_discount}, but got {actual_discount}"


def test_voucher_discount_percent_exceeding_max_discount():
    room_charge = 1000
    kind = "PERCENT"
    value = 30
    max_discount = 200

    expected_discount = 200
    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, f"Expected discount limited by max_discount to {expected_discount}, but got {actual_discount}"
