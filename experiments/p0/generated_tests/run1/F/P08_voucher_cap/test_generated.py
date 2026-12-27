from target import voucher_discount

def test_voucher_discount_percent_capped_by_max_discount():
    room_charge = 1000
    kind = "PERCENT"
    value = 20
    max_discount = 150
    expected_discount = 150

    actual_discount = voucher_discount(room_charge, kind, value, max_discount=max_discount)

    assert actual_discount == expected_discount, f"Expected percentage discount to be capped at {expected_discount}, but got {actual_discount}"

def test_voucher_discount_percent_below_max_discount():
    room_charge = 1000
    kind = "PERCENT"
    value = 20
    max_discount = 250
    expected_discount = 200

    actual_discount = voucher_discount(room_charge, kind, value, max_discount=max_discount)

    assert actual_discount == expected_discount, f"Expected unadjusted percentage discount to be {expected_discount}, but got {actual_discount}"

def test_voucher_discount_fixed_ignores_max_discount():
    room_charge = 1000
    kind = "FIXED"
    value = 200
    max_discount = 150
    expected_discount = 200

    actual_discount = voucher_discount(room_charge, kind, value, max_discount=max_discount)

    assert actual_discount == expected_discount, f"Expected fixed discount to ignore max_discount and return {expected_discount}, but got {actual_discount}"
