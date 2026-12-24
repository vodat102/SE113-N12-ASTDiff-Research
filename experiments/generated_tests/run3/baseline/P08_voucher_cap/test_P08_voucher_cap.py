from decimal import Decimal
import pytest
from target import voucher_discount, round_vnd


def test_round_vnd_typical():
    assert round_vnd(10.5) == 11
    assert round_vnd(10.4) == 10
    assert round_vnd(Decimal("15.5")) == 16


def test_voucher_discount_percent_typical():
    # 10% of 1000 = 100
    assert voucher_discount(room_charge=1000, kind="PERCENT", value=10) == 100


def test_voucher_discount_percent_rounding():
    # 15% of 1234 = 185.1 -> rounds to 185 (HALF_UP)
    assert voucher_discount(room_charge=1234, kind="PERCENT", value=15) == 185


def test_voucher_discount_percent_with_max_discount_below_cap():
    # 20% of 1000 = 200, max_discount = 500 -> result is 200
    assert voucher_discount(room_charge=1000, kind="PERCENT", value=20, max_discount=500) == 200


def test_voucher_discount_percent_with_max_discount_above_cap():
    # 50% of 1000 = 500, max_discount = 200 -> result capped at 200
    assert voucher_discount(room_charge=1000, kind="PERCENT", value=50, max_discount=200) == 200


def test_voucher_discount_percent_exceeding_room_charge_br43():
    # 150% of 1000 = 1500, but BR-43 ensures discount cannot exceed room_charge (1000)
    assert voucher_discount(room_charge=1000, kind="PERCENT", value=150) == 1000


def test_voucher_discount_amount_typical():
    # Fixed amount discount
    assert voucher_discount(room_charge=1000, kind="AMOUNT", value=250) == 250


def test_voucher_discount_amount_exceeding_room_charge_br43():
    # Fixed amount 1500 on room charge 1000 -> capped at 1000 by BR-43
    assert voucher_discount(room_charge=1000, kind="AMOUNT", value=1500) == 1000


def test_voucher_discount_zero_room_charge():
    assert voucher_discount(room_charge=0, kind="PERCENT", value=10) == 0
    assert voucher_discount(room_charge=0, kind="AMOUNT", value=100) == 0


def test_voucher_discount_zero_discount():
    assert voucher_discount(room_charge=1000, kind="PERCENT", value=0) == 0
    assert voucher_discount(room_charge=1000, kind="AMOUNT", value=0) == 0


def test_voucher_discount_decimal_inputs():
    assert voucher_discount(room_charge=Decimal("1000.00"), kind="PERCENT", value=Decimal("10.5")) == 105
    assert voucher_discount(room_charge=Decimal("500"), kind="AMOUNT", value=Decimal("150")) == 150
