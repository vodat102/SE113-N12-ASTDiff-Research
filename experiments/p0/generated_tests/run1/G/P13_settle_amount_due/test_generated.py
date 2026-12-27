import pytest
from target import settle


def test_settle_charge():
    # Stable case: deposit is less than total, requiring a charge
    assert settle(100, 40) == ("CHARGE", 60)


def test_settle_exact():
    # Stable case: deposit equals total, resulting in no balance due
    assert settle(100, 100) == ("NONE", 0)


def test_settle_refund_boundary():
    # Boundary case: deposit exceeds total (overpayment), triggering the refund branch
    assert settle(100, 150) == ("REFUND", 50)
