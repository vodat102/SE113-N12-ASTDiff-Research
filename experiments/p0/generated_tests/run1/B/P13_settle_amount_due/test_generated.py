from target import settle


def test_settle_charge_behavior():
    total_amount = 150
    deposit_amount = 100
    expected_action = "CHARGE"
    expected_amount = 50

    result = settle(total_amount, deposit_amount)

    assert result == (expected_action, expected_amount), f"Expected a charge of {expected_amount}, but got {result}"


def test_settle_boundary_behavior():
    total_amount = 100
    deposit_amount = 100
    expected_action = "NONE"
    expected_amount = 0

    result = settle(total_amount, deposit_amount)

    assert result == (expected_action, expected_amount), f"Expected no balance due, but got {result}"


def test_settle_stable_behavior():
    total_amount = 75
    deposit_amount = 100
    expected_action = "REFUND"
    expected_amount = 25

    result = settle(total_amount, deposit_amount)

    assert result == (expected_action, expected_amount), f"Expected a refund of {expected_amount}, but got {result}"
