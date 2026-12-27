from target import settle


def test_settle_charge():
    total = 100
    deposit_paid = 40
    expected_result = ("CHARGE", 60)

    actual_result = settle(total, deposit_paid)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_settle_stable_zero():
    total = 100
    deposit_paid = 100
    expected_result = ("NONE", 0)

    actual_result = settle(total, deposit_paid)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_settle_boundary_refund():
    total = 100
    deposit_paid = 150
    expected_result = ("REFUND", 50)

    actual_result = settle(total, deposit_paid)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"
