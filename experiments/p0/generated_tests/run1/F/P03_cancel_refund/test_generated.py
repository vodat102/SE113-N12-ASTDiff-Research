from target import calc_refund

def test_calc_refund_modified_tier_midpoint():
    deposit_paid = 1000
    hours_left = 15
    expected_refund = 500
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected {expected_refund} for 15 hours left, but got {actual_refund}"

def test_calc_refund_modified_tier_boundary():
    deposit_paid = 2000
    hours_left = 12
    expected_refund = 1000
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected {expected_refund} at boundary of 12 hours left, but got {actual_refund}"

def test_calc_refund_stable_case_high_tier():
    deposit_paid = 1000
    hours_left = 24
    expected_refund = 1000
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected {expected_refund} for 24 hours left (stable high tier), but got {actual_refund}"
