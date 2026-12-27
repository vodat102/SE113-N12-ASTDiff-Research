from target import voucher_discount

def test_voucher_discount_percent_capped_by_max_discount():
    room_charge = 1000000
    kind = "PERCENT"
    value = 20
    max_discount = 100000
    
    expected_discount = 100000
    
    actual_discount = voucher_discount(room_charge, kind, value, max_discount)
    assert actual_discount == expected_discount, f"Expected percent discount of {expected_discount} when capped by max_discount, but got {actual_discount}."

def test_voucher_discount_percent_uncapped_when_max_discount_is_higher():
    room_charge = 1000000
    kind = "PERCENT"
    value = 20
    max_discount = 300000
    
    expected_discount = 200000
    
    actual_discount = voucher_discount(room_charge, kind, value, max_discount)
    assert actual_discount == expected_discount, f"Expected percent discount of {expected_discount} when max_discount exceeds calculated discount, but got {actual_discount}."

def test_voucher_discount_fixed_ignores_max_discount():
    room_charge = 1000000
    kind = "FIXED"
    value = 150000
    max_discount = 100000
    
    expected_discount = 150000
    
    actual_discount = voucher_discount(room_charge, kind, value, max_discount)
    assert actual_discount == expected_discount, f"Expected fixed discount of {expected_discount} to ignore max_discount, but got {actual_discount}."
