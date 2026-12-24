from decimal import Decimal
import pytest
from target import voucher_discount, round_vnd


def test_round_vnd_typical():
    assert round_vnd(10.4) == 10
    assert round_vnd(10.5) == 11
    assert round_vnd(Decimal("10.6")) == 11


def test_voucher_discount_percent_typical():
    # 10% of 100000 is 10000
    assert voucher_discount(100000, "PERCENT", 10) == 10000


def test_voucher_discount_percent_rounding():
    # 15% of 12345 = 1851.75 -> rounds to 1852 using ROUND_HALF_UP
    assert voucher_discount(12345, "PERCENT", 15) == 1852


def test_voucher_discount_percent_with_max_discount_below_cap():
    # 20% of 50000 = 10000, max_discount = 15000 -> returns 10000
    assert voucher_discount(50000, "PERCENT", 20, max_discount=15000) == 10000


def test_voucher_discount_percent_with_max_discount_above_cap():
    # 50% of 100000 = 50000, max_discount = 20000 -> capped at 20000
    assert voucher_discount(100000, "PERCENT", 50, max_discount=20000) == 20000


def test_voucher_discount_percent_exceeds_room_charge_br43():
    # BR-43: discount cannot exceed room charge
    # 200% of 10000 is 20000, but room charge is 10000 -> capped at 10000
    assert voucher_discount(10000, "PERCENT", 200) == 10000


def test_voucher_discount_fixed_typical():
    # Fixed discount of 5000 on 50000 room charge
    assert voucher_discount(50000, "FIXED", 5000) == 5000


def test_voucher_discount_fixed_exceeds_room_charge_br43():
    # BR-43: Fixed discount larger than room charge is capped at room charge
    assert voucher_discount(20000, "FIXED", 25000) == 20000


def test_voucher_discount_fixed_with_max_discount_ignored():
    # max_discount argument is typically ignored or not applied in the "FIXED" branch
    # based on the implementation structure where `else: d = value`
    assert voucher_discount(50000, "FIXED", 15000, max_discount=5000) == 15000


def test_voucher_discount_zero_room_charge():
    assert voucher_discount(0, "PERCENT", 10) == 0
    assert voucher_discount(0, "FIXED", 5000) == 0


def test_voucher_discount_zero_percentage_and_value():
    assert voucher_discount(100000, "PERCENT", 0) == 0
    assert voucher_discount(100000, "FIXED", 0) == 0
