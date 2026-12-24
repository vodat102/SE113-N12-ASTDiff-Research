from target import settle


def test_settle_charge():
    """Test when deposit paid is less than total, resulting in a charge."""
    result = settle(100.0, 40.0)
    assert result == ("CHARGE", 60.0)


def test_settle_refund():
    """Test when deposit paid is greater than total, resulting in a refund."""
    result = settle(50.0, 80.0)
    assert result == ("REFUND", 30.0)


def test_settle_none():
    """Test when deposit paid equals total, resulting in no action."""
    result = settle(75.50, 75.50)
    assert result == ("NONE", 0)


def test_settle_zero_total_and_deposit():
    """Test when both total and deposit are zero."""
    result = settle(0.0, 0.0)
    assert result == ("NONE", 0)


def test_settle_zero_total_with_deposit():
    """Test when total is zero but a deposit was paid (full refund)."""
    result = settle(0.0, 50.0)
    assert result == ("REFUND", 50.0)


def test_settle_total_with_zero_deposit():
    """Test when deposit is zero and there is a positive total (full charge)."""
    result = settle(100.0, 0.0)
    assert result == ("CHARGE", 100.0)


def test_settle_integer_values():
    """Test function with integer inputs."""
    assert settle(100, 30) == ("CHARGE", 70)
    assert settle(30, 100) == ("REFUND", 70)
    assert settle(50, 50) == ("NONE", 0)


def test_settle_floating_point_precision():
    """Test function with floating-point values to ensure accurate calculations."""
    result = settle(0.3, 0.1)
    # Due to floating point arithmetic in Python, 0.3 - 0.1 is ~0.19999999999999998
    assert result[0] == "CHARGE"
    assert abs(result[1] - 0.2) < 1e-9
