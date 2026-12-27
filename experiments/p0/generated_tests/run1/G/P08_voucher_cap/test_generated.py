from target import voucher_discount
import pytest


def test_voucher_discount_capped_by_max_discount():
    # Boundary case: max_discount is lower than the calculated percentage discount
    assert voucher_discount(1000, "PERCENT", 20, max_discount=150) == 150


def test_voucher_discount_unchanged_below_max_discount():
    # Stable case: calculated percentage discount is below max_discount
    assert voucher_discount(1000, "PERCENT", 20, max_discount=250) == 200


def test_voucher_discount_ignores_max_discount_for_fixed():
    # Stable case: max_discount is provided for a FIXED voucher, so it is ignored
    assert voucher_discount(1000, "FIXED", 200, max_discount=150) == 200
