from target import settle


def test_settle_unchanged_positive_balance():
    assert settle(100, 40) == ("CHARGE", 60)


def test_settle_boundary_exact_zero():
    assert settle(50, 50) == ("NONE", 0)


def test_settle_boundary_floating_point_precision():
    assert settle(50, 50.01) == ("REFUND", 0.01)
