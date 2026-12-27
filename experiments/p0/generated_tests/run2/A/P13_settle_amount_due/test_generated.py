from target import settle


def test_settle_charge_behavior():
    total_amount = 150
    deposit_amount = 50
    expected_result = ("CHARGE", 100)

    actual_result = settle(total_amount, deposit_amount)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_settle_boundary_behavior():
    total_amount = 100
    deposit_amount = 100
    expected_result = ("NONE", 0)

    actual_result = settle(total_amount, deposit_amount)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_settle_stable_behavior():
    total_amount = 50
    deposit_amount = 150
    expected_result = ("REFUND", 100)

    actual_result = settle(total_amount, deposit_amount)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"
