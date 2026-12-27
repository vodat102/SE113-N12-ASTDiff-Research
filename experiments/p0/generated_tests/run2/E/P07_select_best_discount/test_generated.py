from target import select_best_discount

def test_select_best_discount_boundary_equal():
    vip_discount = 10
    voucher_discount = 10
    expected = ("VIP", 10)
    actual = select_best_discount(vip_discount, voucher_discount)
    assert actual == expected, f"Expected VIP discount on tie, got {actual}"

def test_select_best_discount_stable_voucher_higher():
    vip_discount = 10
    voucher_discount = 15
    expected = ("VOUCHER", 15)
    actual = select_best_discount(vip_discount, voucher_discount)
    assert actual == expected, f"Expected VOUCHER discount when voucher is higher, got {actual}"

def test_select_best_discount_stable_vip_higher():
    vip_discount = 15
    voucher_discount = 10
    expected = ("VIP", 15)
    actual = select_best_discount(vip_discount, voucher_discount)
    assert actual == expected, f"Expected VIP discount when VIP is higher, got {actual}"
