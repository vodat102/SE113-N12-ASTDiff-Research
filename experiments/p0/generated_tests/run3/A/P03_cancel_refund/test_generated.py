from target import calc_refund

def test_calc_refund_full_refund_boundary():
    deposit_paid = 1000
    hours_left = 24
    expected_refund = 1000
    
    actual_refund = calc_refund(deposit_paid, hours_left)
    
    assert actual_refund == expected_refund, f"Expected {expected_refund} for 24 hours left, but got {actual_refund}"


def test_calc_refund_partial_refund_boundary():
    deposit_paid = 1000
    hours_left = 12
    expected_refund = 500
    
    actual_refund = calc_refund(deposit_paid, hours_left)
    
    assert actual_refund == expected_refund, f"Expected {expected_refund} for 12 hours left, but got {actual_refund}"


def test_calc_refund_stable_no_refund():
    deposit_paid = 1000
    hours_left = 5
    expected_refund = 0
    
    actual_refund = calc_refund(deposit_paid, hours_left)
    
    assert actual_refund == expected_refund, f"Expected {expected_refund} for 5 hours left, but got {actual_refund}"
