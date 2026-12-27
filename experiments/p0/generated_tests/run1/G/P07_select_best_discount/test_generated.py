from target import select_best_discount


def test_select_best_discount_voucher_wins():
    # Stable case: voucher_discount is strictly greater than vip_discount
    assert select_best_discount(10, 15) == ("VOUCHER", 15)


def test_select_best_discount_vip_wins():
    # Stable case: vip_discount is strictly greater than voucher_discount
    assert select_best_discount(15, 10) == ("VIP", 15)


def test_select_best_discount_exact_tie():
    # Boundary case: vip_discount equals voucher_discount, favoring VIP in current behavior
    assert select_best_discount(10, 10) == ("VIP", 10)
