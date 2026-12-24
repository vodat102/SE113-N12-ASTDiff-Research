from decimal import Decimal
from target import hourly_charge


def test_hourly_charge_exceeds_cap_at_eleven_hours():
    nightly_rate = Decimal("1000000")
    hours = 11
    # NEW behavior: 30% + 10% * 8 extra hours = 110% of nightly_rate
    # OLD behavior: capped at 100% due to min(100, ...)
    expected_charge = Decimal("1100000.00")
    
    actual_charge = hourly_charge(nightly_rate, hours)
    
    assert actual_charge == expected_charge, f"Expected hourly charge for {hours} hours to be {expected_charge}, but got {actual_charge}"


def test_hourly_charge_unchanged_behavior_under_threshold():
    nightly_rate = Decimal("1000000")
    hours = 3
    # Unchanged behavior: hours <= 3 return a base ratio of 30%
    expected_charge = Decimal("300000.00")
    
    actual_charge = hourly_charge(nightly_rate, hours)
    
    assert actual_charge == expected_charge, f"Expected hourly charge for {hours} hours to remain unchanged at {expected_charge}, but got {actual_charge}"
