from target import voucher_discount


def test_voucher_discount_percent_kind():
    expected_discount = 20000
    actual_discount = voucher_discount(100000, "PERCENT", 20)
    assert actual_discount == expected_discount, "Should calculate correct percentage discount of room charge"


def test_voucher_discount_boundary_max_discount():
    expected_discount = 50000
    actual_discount = voucher_discount(200000, "PERCENT", 50, max_discount=50000)
    assert actual_discount == expected_discount, "Should cap the percentage discount at max_discount boundary"


def test_voucher_discount_stable_fixed_kind():
    expected_discount = 30000
    actual_discount = voucher_discount(100000, "FIXED", 30000)
    assert actual_discount == expected_discount, "Should return fixed value for non-PERCENT kind"
