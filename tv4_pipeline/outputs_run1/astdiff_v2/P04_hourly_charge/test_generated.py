from decimal import Decimal
from target import hourly_charge


def test_hourly_charge_nightly_rate_exceeds_old_cap():
    nightly_rate = Decimal("1000000")
    hours = 8
    # OLD behavior for 8 hours: min(100, 30 + 15 * 5) = 100% -> 1000000
    # NEW behavior for 8 hours: 30 + 10 * 5 = 80% -> 800000
    expected_charge = Decimal("800000")

    actual_charge = hourly_charge(nightly_rate, hours)

    assert actual_charge == expected_charge, (
        f"Expected hourly charge for {hours} hours to be {expected_charge}, "
        f"reflecting the new linear 10% rate without the old 100% cap, but got {actual_charge}"
    )


def test_hourly_charge_unchanged_threshold_behavior():
    nightly_rate = Decimal("1000000")
    hours = 3
    # Both OLD and NEW behavior for 3 hours: 30% -> 300000
    expected_charge = Decimal("300000")

    actual_charge = hourly_charge(nightly_rate, hours)

    assert actual_charge == expected_charge, (
        f"Expected hourly charge for {hours} hours to remain unchanged at {expected_charge}, "
        f"but got {actual_charge}"
    )
