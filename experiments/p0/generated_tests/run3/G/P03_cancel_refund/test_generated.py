from target import calc_refund

def test_calc_refund_full_tier():
    # Stable case: hours_left = 25 (>= 24) triggers the 100% refund tier
    assert calc_refund(100000, 25) == 100000

def test_calc_refund_intermediate_tier_updated():
    # Stable case: hours_left = 18 (>= 12 and < 24) triggers the updated 50% refund tier
    assert calc_refund(100000, 18) == 50000

def test_calc_refund_boundary_hours_12():
    # Boundary case: hours_left = 12 transitions into the updated 50% intermediate tier
    assert calc_refund(100000, 12) == 50000
