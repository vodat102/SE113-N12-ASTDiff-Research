from target import settle


def test_settle_charge_behavior():
    total_amount = 100
    deposit_amount = 40
    expected_result = ("CHARGE", 60)

    actual_result = settle(total_amount, deposit_amount)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_settle_boundary_zero_amount_due():
    total_amount = 50
    deposit_amount = 50
    expected_result = ("NONE", 0)

    actual_result = settle(total_amount, deposit_amount)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_settle_stable_refund_behavior():
    total_amount = 30
    deposit_amount = 80
    expected_result = ("REFUND", 50)

    actual_result = settle(total_amount, deposit_amount)

    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"
