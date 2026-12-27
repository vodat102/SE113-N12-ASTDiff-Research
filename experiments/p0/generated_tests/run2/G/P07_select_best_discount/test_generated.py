from target import select_best_discount


def test_select_best_discount_boundary_equal():
    assert select_best_discount(10, 10) == ("VIP", 10)


def test_select_best_discount_stable_voucher_higher():
    assert select_best_discount(10, 15) == ("VOUCHER", 15)


def test_select_best_discount_stable_vip_higher():
    assert select_best_discount(15, 10) == ("VIP", 15)
