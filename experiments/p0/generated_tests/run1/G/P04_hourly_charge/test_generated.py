from target import hourly_charge


def test_hourly_charge_stable_case():
    # Stable case: hours <= 3 (hours = 3) produces identical stable behavior
    # Nightly rate = 10,000, ratio for 3 hours is 30% -> 3,000
    assert hourly_charge(10000, 3) == 3000


def test_hourly_charge_boundary_case_first_extra():
    # Boundary case: hours = 4 (first extra hour beyond 3)
    # Nightly rate = 10,000, new ratio is 40% (30 + 10 * 1) -> 4,000
    assert hourly_charge(10000, 4) == 4000


def test_hourly_charge_boundary_case_uncapped():
    # Boundary case: hours = 11 (exceeds previous cap of 10)
    # Nightly rate = 10,000, new ratio is 110% (30 + 10 * 8) -> 11,000
    assert hourly_charge(10000, 11) == 11000
