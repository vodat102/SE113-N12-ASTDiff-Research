from target import voucher_discount


def test_voucher_discount_percent_with_max_discount_capping():
    room_charge = 1000
    kind = "PERCENT"
    value = 50
    max_discount = 200
    expected_discount = 200
    
    actual_discount = voucher_discount(room_charge, kind, value, max_discount)
    
    assert actual_discount == expected_discount, f"Expected discount to be capped at max_discount, got {actual_discount}"


def test_voucher_discount_percent_boundary_max_discount_none():
    room_charge = 1000
    kind = "PERCENT"
    value = 10
    max_discount = None
    expected_discount = 100
    
    actual_discount = voucher_discount(room_charge, kind, value, max_discount)
    
    assert actual_discount == expected_discount, f"Expected percentage discount without max_discount, got {actual_discount}"


def test_voucher_discount_stable_fixed_kind():
    room_charge = 500
    kind = "FIXED"
    value = 150
    max_discount = 100
    expected_discount = 150
    
    actual_discount = voucher_discount(room_charge, kind, value, max_discount)
    
    assert actual_discount == expected_discount, f"Expected fixed discount to ignore max_discount and respect room_charge, got {actual_discount}"
