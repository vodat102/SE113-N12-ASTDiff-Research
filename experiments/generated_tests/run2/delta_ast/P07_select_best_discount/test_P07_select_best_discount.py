import pytest
from target import select_best_discount


def test_select_best_discount_equal_values_prioritizes_vip():
    """
    Test that when vip_discount and voucher_discount are equal,
    the new behavior correctly prioritizes the VIP discount over the voucher.
    """
    vip_discount = 10
    voucher_discount = 10
    expected_result = ("VIP", 10)

    result = select_best_discount(vip_discount, voucher_discount)

    assert result == expected_result, (
        f"Expected tie-breaker to favor VIP resulting in {expected_result}, "
        f"but got {result}"
    )


def test_select_best_discount_voucher_strictly_greater():
    """
    Test that when the voucher discount is strictly greater than the VIP discount,
    the voucher is selected (Unchanged Behavior).
    """
    vip_discount = 10
    voucher_discount = 15
    expected_result = ("VOUCHER", 15)

    result = select_best_discount(vip_discount, voucher_discount)

    assert result == expected_result, (
        f"Expected greater voucher discount to result in {expected_result}, "
        f"but got {result}"
    )


def test_select_best_discount_vip_strictly_greater():
    """
    Test that when the VIP discount is strictly greater than the voucher discount,
    the VIP discount is selected (Unchanged Behavior).
    """
    vip_discount = 15
    voucher_discount = 10
    expected_result = ("VIP", 15)

    result = select_best_discount(vip_discount, voucher_discount)

    assert result == expected_result, (
        f"Expected greater VIP discount to result in {expected_result}, "
        f"but got {result}"
    )
