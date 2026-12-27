from target import settle
import pytest


def test_settle_positive_due():
    assert settle(100, 40) == ("CHARGE", 60)


def test_settle_boundary_exact_payment():
    assert settle(100, 100) == ("NONE", 0)


def test_settle_stable_overpayment():
    assert settle(100, 150) == ("REFUND", 50)
