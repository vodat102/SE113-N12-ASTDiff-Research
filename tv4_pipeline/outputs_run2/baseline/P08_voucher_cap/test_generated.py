from decimal import Decimal
import pytest
from target import voucher_discount, round_vnd


def test_round_vnd_typical():
    assert round_vnd(10.5) == 11
    assert round_vnd(10.4) == 10
    assert round_vnd(Decimal("15.6")) == 16


def test_voucher_discount_percent_typical():
    # 10% of 1000 = 100
    assert voucher_discount(1000, "PERCENT", 10) == 100


def test_voucher_discount_percent_rounding():
    # 10% of 1255 = 125.5 -> rounds to 126 using ROUND_HALF_UP
    assert voucher_discount(1255, "PERCENT", 10) == 126


def test_voucher_discount_percent_with_max_discount():
    # 50% of 1000 = 500, but max_discount is 200 -> capped at 200
    assert voucher_discount(1000, "PERCENT", 50, max_discount=200) == 200


def test_voucher_discount_percent_below_max_discount():
    # 10% of 1000 = 100, max_discount is 200 -> returns 100
    assert voucher_discount(1000, "PERCENT", 10, max_discount=200) == 100


def test_voucher_discount_percent_exceeds_room_charge(monkeypatch):
    # BR-43: discount cannot exceed room charge
    # 200% of 500 = 1000, but room charge is 500 -> capped at 500
    assert voucher_discount(500, "PERCENT", 200) == 500


def test_voucher_discount_fixed_typical():
    # Fixed discount of 150 on 1000 room charge
    assert voucher_discount(1000, "FIXED", 150) == 150


def test_voucher_discount_fixed_exceeds_room_charge():
    # BR-43: Fixed discount larger than room charge is capped at room charge
    assert voucher_discount(500, "FIXED", 600) == 500


def test_voucher_discount_zero_room_charge():
    assert voucher_discount(0, "PERCENT", 10) == 0
    assert voucher_discount(0, "FIXED", 100) == 0


def test_voucher_discount_zero_value():
    assert voucher_discount(1000, "PERCENT", 0) == 0
    assert voucher_discount(1000, "FIXED", 0) == 0


def test_voucher_discount_decimal_inputs():
    room_charge = Decimal("1500.50")
    # 20% of 1500.50 = 300.1
    assert voucher_discount(room_charge, "PERCENT", Decimal("20")) == 300
