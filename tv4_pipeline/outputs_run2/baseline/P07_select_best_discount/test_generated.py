from target import select_best_discount


def test_select_best_discount_voucher_wins():
    """Test when voucher discount is strictly greater than VIP discount."""
    result = select_best_discount(vip_discount=10.0, voucher_discount=15.0)
    assert result == ("VOUCHER", 15.0)


def test_select_best_discount_vip_wins():
    """Test when VIP discount is strictly greater than voucher discount."""
    result = select_best_discount(vip_discount=20.0, voucher_discount=10.0)
    assert result == ("VIP", 20.0)


def test_select_best_discount_equal_discounts():
    """Test boundary case when both discounts are equal.
    
    According to the implementation:
        if voucher_discount > vip_discount:
            ...
        return ("VIP", vip_discount)
    When equal, it should default to VIP.
    """
    result = select_best_discount(vip_discount=15.0, voucher_discount=15.0)
    assert result == ("VIP", 15.0)


def test_select_best_discount_zero_values():
    """Test edge case where both discounts are zero."""
    result = select_best_discount(vip_discount=0.0, voucher_discount=0.0)
    assert result == ("VIP", 0.0)


def test_select_best_discount_voucher_zero_vip_positive():
    """Test when voucher is zero and VIP is positive."""
    result = select_best_discount(vip_discount=5.0, voucher_discount=0.0)
    assert result == ("VIP", 5.0)


def test_select_best_discount_vip_zero_voucher_positive():
    """Test when VIP is zero and voucher is positive."""
    result = select_best_discount(vip_discount=0.0, voucher_discount=5.0)
    assert result == ("VOUCHER", 5.0)


def test_select_best_discount_integer_values():
    """Test with integer inputs instead of floats."""
    result = select_best_discount(vip_discount=10, voucher_discount=25)
    assert result == ("VOUCHER", 25)


def test_select_best_discount_floating_point_precision():
    """Test with small floating point differences."""
    result = select_best_discount(vip_discount=10.001, voucher_discount=10.002)
    assert result == ("VOUCHER", 10.002)
