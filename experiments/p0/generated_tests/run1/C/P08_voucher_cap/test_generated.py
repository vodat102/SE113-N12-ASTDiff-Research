from target import voucher_discount


def test_voucher_discount_percent_below_max():
    room_charge = 1000
    kind = "PERCENT"
    value = 10
    max_discount = 200
    expected_discount = 100

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, f"Expected percent discount below max to be {expected_discount}, got {actual_discount}"


def test_voucher_discount_percent_capped_by_max():
    room_charge = 1000
    kind = "PERCENT"
    value = 50
    max_discount = 200
    expected_discount = 200

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, f"Expected percent discount capped by max to be {expected_discount}, got {actual_discount}"


def test_voucher_discount_stable_fixed():
    room_charge = 1000
    kind = "FIXED"
    value = 150
    max_discount = None
    expected_discount = 150

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, f"Expected fixed voucher discount to be {expected_discount}, got {actual_discount}"
