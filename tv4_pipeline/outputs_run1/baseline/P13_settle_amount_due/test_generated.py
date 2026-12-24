from target import settle


def test_settle_charge():
    """Test when the deposit paid is less than the total, resulting in a charge."""
    result = settle(100.0, 60.0)
    assert result == ("CHARGE", 40.0)


def test_settle_refund():
    """Test when the deposit paid is greater than the total, resulting in a refund."""
    result = settle(60.0, 100.0)
    assert result == ("REFUND", 40.0)


def test_settle_none():
    """Test when the deposit paid exactly equals the total."""
    result = settle(100.0, 100.0)
    assert result == ("NONE", 0)


def test_settle_zero_total_and_deposit():
    """Test when both total and deposit are zero."""
    result = settle(0.0, 0.0)
    assert result == ("NONE", 0)


def test_settle_integer_values():
    """Test that integer inputs work correctly and return expected types/values."""
    assert settle(150, 50) == ("CHARGE", 100)
    assert settle(50, 150) == ("REFUND", 100)
    assert settle(50, 50) == ("NONE", 0)


def test_settle_floating_point_precision():
    """Test with floating-point values to ensure accurate difference calculations."""
    result = settle(10.30, 5.10)
    assert result[0] == "CHARGE"
    assert abs(result[1] - 5.20) < 1e-9

    result_refund = settle(5.10, 10.30)
    assert result_refund[0] == "REFUND"
    assert abs(result_refund[1] - 5.20) < 1e-9
