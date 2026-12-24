import pytest
from target import select_best_discount


def test_select_best_discount_prefers_vip_when_discounts_are_equal():
    """Verify that when VIP and voucher discounts are equal, VIP takes precedence."""
    vip_discount = 10
    voucher_discount = 10
    
    selected_name, selected_value = select_best_discount(vip_discount, voucher_discount)
    
    assert selected_name == "VIP", f"Expected 'VIP' when discounts are equal, got {selected_name!r}"
    assert selected_value == 10, f"Expected discount value 10, got {selected_value}"


def test_select_best_discount_prefers_voucher_when_voucher_is_strictly_greater():
    """Verify that voucher is selected when its value strictly exceeds the VIP discount."""
    vip_discount = 10
    voucher_discount = 15
    
    selected_name, selected_value = select_best_discount(vip_discount, voucher_discount)
    
    assert selected_name == "VOUCHER", f"Expected 'VOUCHER' when voucher is strictly greater, got {selected_name!r}"
    assert selected_value == 15, f"Expected discount value 15, got {selected_value}"


def test_select_best_discount_prefers_vip_when_vip_is_strictly_greater():
    """Verify that VIP is selected when its value strictly exceeds the voucher discount."""
    vip_discount = 20
    voucher_discount = 15
    
    selected_name, selected_value = select_best_discount(vip_discount, voucher_discount)
    
    assert selected_name == "VIP", f"Expected 'VIP' when VIP is strictly greater, got {selected_name!r}"
    assert selected_value == 20, f"Expected discount value 20, got {selected_value}"
