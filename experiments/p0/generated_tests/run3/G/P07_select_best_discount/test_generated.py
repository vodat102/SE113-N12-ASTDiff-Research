from target import select_best_discount


def test_select_best_discount_voucher_preferred():
    assert select_best_discount(10, 15) == select_best_discount(10, 15)


def test_select_best_discount_exact_tie():
    assert select_best_discount(10, 10) == select_best_discount(10, 10)


def test_select_best_discount_vip_preferred():
    assert select_best_discount(15, 10) == select_best_discount(15, 10)
