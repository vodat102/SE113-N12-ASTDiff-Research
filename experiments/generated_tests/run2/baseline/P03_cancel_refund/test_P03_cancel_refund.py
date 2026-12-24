from decimal import Decimal
import pytest
from target import calc_refund, refund_percent, round_vnd


def test_round_vnd_typical():
    assert round_vnd(10.4) == 10
    assert round_vnd(10.5) == 11
    assert round_vnd(10.6) == 11
    assert round_vnd(Decimal("123.456")) == 123


def test_refund_percent_boundaries():
    assert refund_percent(48) == 100
    assert refund_percent(24) == 100
    assert refund_percent(23.9) == 50
    assert refund_percent(12) == 50
    assert refund_percent(11.9) == 0
    assert refund_percent(0) == 0
    assert refund_percent(-5) == 0


def test_calc_refund_full_refund():
    # hours_left >= 24 (100% refund)
    assert calc_refund(1000000, 24) == 1000000
    assert calc_refund(1000000, 48) == 1000000
    assert calc_refund("1000000.00", 25) == 1000000


def test_calc_refund_half_refund():
    # 12 <= hours_left < 24 (50% refund)
    assert calc_refund(1000000, 12) == 500000
    assert calc_refund(1000000, 18) == 500000
    assert calc_refund(1000000, 23.9) == 500000


def test_calc_refund_no_refund():
    # hours_left < 12 (0% refund)
    assert calc_refund(1000000, 11.9) == 0
    assert calc_refund(1000000, 5) == 0
    assert calc_refund(1000000, 0) == 0
    assert calc_refund(1000000, -10) == 0


def test_calc_refund_rounding_half_up():
    # Test HALF_UP rounding behavior specifically
    # 50% of 100,001 is 50,000.5 -> should round up to 50,001
    assert calc_refund(100001, 12) == 50001

    # 50% of 100,003 is 50,001.5 -> should round up to 50,002
    assert calc_refund(100003, 12) == 50002

    # 50% of 100,002 is 50,001.0 -> should be 50,001
    assert calc_refund(100002, 12) == 50001


def test_calc_refund_string_and_decimal_inputs():
    assert calc_refund(Decimal("500000.50"), 24) == 500001
    assert calc_refund("200000", "12") == 100000
