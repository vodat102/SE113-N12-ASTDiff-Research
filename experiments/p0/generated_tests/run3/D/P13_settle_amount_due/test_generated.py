from target import settle


def test_settle_charge():
    total = 150
    deposit_paid = 100
    expected_result = ("CHARGE", 50)
    result = settle(total, deposit_paid)
    assert result == expected_result, f"Expected {expected_result}, but got {result}"


def test_settle_boundary_none():
    total = 100
    deposit_paid = 100
    expected_result = ("NONE", 0)
    result = settle(total, deposit_paid)
    assert result == expected_result, f"Expected {expected_result}, but got {result}"


def test_settle_stable_refund():
    total = 80
    deposit_paid = 100
    expected_result = ("REFUND", 20)
    result = settle(total, deposit_paid)
    assert result == expected_result, f"Expected {expected_result}, but got {result}"
