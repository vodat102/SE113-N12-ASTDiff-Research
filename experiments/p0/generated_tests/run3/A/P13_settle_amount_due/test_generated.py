from target import settle


def test_settle_charge():
    total_amount = 150
    deposit_amount = 50
    expected_result = ("CHARGE", 100)

    actual_result = settle(total_amount, deposit_amount)

    assert actual_result == expected_result, f"Expected {expected_result} when total exceeds deposit, but got {actual_result}"


def test_settle_boundary_none():
    total_amount = 100
    deposit_amount = 100
    expected_result = ("NONE", 0)

    actual_result = settle(total_amount, deposit_amount)

    assert actual_result == expected_result, f"Expected {expected_result} when total equals deposit, but got {actual_result}"


def test_settle_stable_refund():
    total_amount = 75
    deposit_amount = 100
    expected_result = ("REFUND", 25)

    actual_result = settle(total_amount, deposit_amount)

    assert actual_result == expected_result, f"Expected {expected_result} when deposit exceeds total, but got {actual_result}"
