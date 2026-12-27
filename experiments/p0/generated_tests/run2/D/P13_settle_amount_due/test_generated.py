from target import settle


def test_settle_charge_behavior():
    total = 100
    deposit_paid = 40
    expected_result = ("CHARGE", 60)
    actual_result = settle(total, deposit_paid)
    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_settle_boundary_zero_amount_due():
    total = 50
    deposit_paid = 50
    expected_result = ("NONE", 0)
    actual_result = settle(total, deposit_paid)
    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_settle_stable_refund_behavior():
    total = 30
    deposit_paid = 80
    expected_result = ("REFUND", 50)
    actual_result = settle(total, deposit_paid)
    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"
