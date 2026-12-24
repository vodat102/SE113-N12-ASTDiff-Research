import pytest
from target import late_checkout_fee


@pytest.mark.parametrize(
    "checkout_hour, checkout_minute, expected_fee",
    [
        (12, 0, 0),
        (11, 59, 0),
    ],
)
def test_boundary_checkout_at_and_before_noon(checkout_hour, checkout_minute, expected_fee):
    """Verify that checkouts at or before 12:00 PM incur a zero late fee under the new inclusive rule."""
    sample_nightly_rate = 1000
    fee_result = late_checkout_fee(sample_nightly_rate, checkout_hour, checkout_minute)
    
    assert fee_result == expected_fee, (
        f"Expected late checkout fee of {expected_fee} for checkout at "
        f"{checkout_hour:02d}:{checkout_minute:02d}, but got {fee_result}."
    )


def test_unchanged_behavior_after_noon_threshold():
    """Verify that checkouts strictly after 12:00 PM continue to assess the correct fee tier."""
    sample_nightly_rate = 100
    checkout_hour = 12
    checkout_minute = 1
    expected_late_fee = sample_nightly_rate * 30 // 100

    fee_result = late_checkout_fee(sample_nightly_rate, checkout_hour, checkout_minute)

    assert fee_result == expected_late_fee, (
        f"Expected late checkout fee of {expected_late_fee} for checkout at "
        f"{checkout_hour:02d}:{checkout_minute:02d}, but got {fee_result}."
    )
