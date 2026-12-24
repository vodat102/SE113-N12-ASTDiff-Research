import pytest
from target import late_checkout_fee


@pytest.mark.parametrize(
    "nightly_rate, hour, minute, expected_fee",
    [
        (200.0, 12, 0, 0.0),
    ],
)
def test_late_checkout_fee_at_exact_noon_is_free(nightly_rate, hour, minute, expected_fee):
    """Verify that a checkout at exactly 12:00 PM incurs no fee (new inclusive boundary behavior)."""
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Expected zero fee for checkout at {hour}:{minute:02d}, got {actual_fee}"


@pytest.mark.parametrize(
    "nightly_rate, hour, minute, expected_fee",
    [
        (200.0, 11, 59, 0.0),
        (200.0, 12, 1, 60.0),
    ],
)
def test_late_checkout_fee_boundary_adjacent_minutes(nightly_rate, hour, minute, expected_fee):
    """Verify unchanged or correct tiered fees for minutes immediately before and after noon."""
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Fee calculation mismatch for checkout at {hour}:{minute:02d}"


@pytest.mark.parametrize(
    "nightly_rate, hour, minute, expected_fee",
    [
        (100.0, 10, 30, 0.0),
    ],
)
def test_late_checkout_fee_unchanged_early_morning(nightly_rate, hour, minute, expected_fee):
    """Verify that checkouts occurring well before 12:00 PM remain free."""
    actual_fee = late_checkout_fee(nightly_rate, hour, minute)
    assert actual_fee == expected_fee, f"Early checkout at {hour}:{minute:02d} should not incur a fee, got {actual_fee}"
