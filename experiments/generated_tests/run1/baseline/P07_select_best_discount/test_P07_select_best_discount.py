from target import select_best_discount


def test_select_best_discount_voucher_wins():
    """Test when voucher discount is strictly greater than VIP discount."""
    result = select_best_discount(vip_discount=10.0, voucher_discount=15.0)
    assert result == ("VOUCHER", 15.0)


def test_select_best_discount_vip_wins():
    """Test when VIP discount is strictly greater than voucher discount."""
    result = select_best_discount(vip_discount=20.0, voucher_discount=15.0)
    assert result == ("VIP", 20.0)


def test_select_best_discount_equal_discounts():
    """Test boundary case when VIP discount and voucher discount are equal.
    
    According to the implementation: `if voucher_discount > vip_discount:` 
    will be False for equal values, falling back to return VIP.
    """
    result = select_best_discount(vip_discount=15.0, voucher_discount=15.0)
    assert result == ("VIP", 15.0)


def test_select_best_discount_zero_values():
    """Test edge case where both discounts are zero."""
    result = select_best_discount(vip_discount=0.0, voucher_discount=0.0)
    assert result == ("VIP", 0.0)


def test_select_best_discount_negative_values():
    """Test edge case with negative discount values."""
    result = select_best_discount(vip_discount=-5.0, voucher_discount=-10.0)
    assert result == ("VIP", -5.0)


def test_select_best_discount_voucher_positive_vip_negative():
    """Test edge case where voucher is positive and VIP is negative."""
    result = select_best_discount(vip_discount=-5.0, voucher_discount=10.0)
    assert result == ("VOUCHER", 10.0)
