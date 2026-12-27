import pytest
from target import voucher_discount

def test_voucher_discount_percentage_below_cap():
    # Stable case: percentage discount is below the max_discount cap
    result = voucher_discount(1000000, "PERCENT", 10, 200000)
    assert result == 100000

def test_voucher_discount_percentage_exceeding_cap():
    # Percentage discount exceeds the max_discount cap, should be clamped
    result = voucher_discount(1000000, "PERCENT", 20, 100000)
    assert result == 100000

def test_voucher_discount_percentage_max_discount_omitted():
    # Boundary case: max_discount is None, cap is ignored
    result = voucher_discount(1000000, "PERCENT", 20, None)
    assert result == 200000
