from target import select_best_discount


def test_select_best_discount_voucher_wins():
    """Test when the voucher discount is strictly greater than the VIP discount."""
    result = select_best_discount(vip_discount=10.0, voucher_discount=15.0)
    assert result == ("VOUCHER", 15.0)


def test_select_best_discount_vip_wins():
    """Test when the VIP discount is strictly greater than the voucher discount."""
    result = select_best_discount(vip_discount=20.0, voucher_discount=10.0)
    assert result == ("VIP", 20.0)


def test_select_best_discount_equal_discounts():
    """Test the boundary case where both discounts are equal.

    According to the implementation: `if voucher_discount > vip_discount:`
    If they are equal, it falls through to return VIP.
    """
    result = select_best_discount(vip_discount=15.0, voucher_discount=15.0)
    assert result == ("VIP", 15.0)


def test_select_best_discount_zero_discounts():
    """Test when both discounts are zero."""
    result = select_best_discount(vip_discount=0.0, voucher_discount=0.0)
    assert result == ("VIP", 0.0)


def test_select_best_discount_negative_discounts():
    """Test behavior with negative discount values (edge case)."""
    # voucher (-5) > vip (-10) is True
    result = select_best_discount(vip_discount=-10.0, voucher_discount=-5.0)
    assert result == ("VOUCHER", -5.0)

    # vip (-2) > voucher (-5) is True, voucher > vip is False -> VIP
    result = select_best_discount(vip_discount=-2.0, voucher_discount=-5.0)
    assert result == ("VIP", -2.0)


def test_select_best_discount_integer_values():
    """Test with integer inputs instead of floats."""
    result = select_best_discount(vip_discount=5, voucher_discount=10)
    assert result == ("VOUCHER", 10)

    result = select_best_discount(vip_discount=10, voucher_discount=5)
    assert result == ("VIP", 10)
