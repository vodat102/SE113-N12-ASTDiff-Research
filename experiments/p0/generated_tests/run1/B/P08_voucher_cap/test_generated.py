from target import voucher_discount


def test_voucher_discount_percent_basic():
    room_charge = 1000
    kind = "PERCENT"
    value = 10
    expected_discount = 100
    actual_discount = voucher_discount(room_charge, kind, value)
    assert actual_discount == expected_discount, "Should calculate the correct percentage discount of the room charge."


def test_voucher_discount_percent_max_discount_boundary():
    room_charge = 1000
    kind = "PERCENT"
    value = 50
    max_discount = 200
    expected_discount = 200
    actual_discount = voucher_discount(room_charge, kind, value, max_discount=max_discount)
    assert actual_discount == expected_discount, "Should cap the percentage discount at max_discount."


def test_voucher_discount_stable_fixed_kind():
    room_charge = 1000
    kind = "FIXED"
    value = 150
    expected_discount = 150
    actual_discount = voucher_discount(room_charge, kind, value)
    assert actual_discount == expected_discount, "Should return the fixed value as the discount when kind is not PERCENT."
