import pytest
from target import late_checkout_fee


@pytest.mark.parametrize(
    "nightly_rate, hour, minute, expected_fee",
    [
        (1000, 12, 0, 0),
        (200, 12, 0, 0),
    ],
)
def test_late_checkout_fee_exact_boundary_inclusive(nightly_rate, hour, minute, expected_fee):
    """Verify that checkout at exactly 12:00 PM incurs no late fee (inclusive boundary)."""
    fee = late_checkout_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, f"Expected 0 fee at 12:00, got {fee}"


@pytest.mark.parametrize(
    "nightly_rate, hour, minute, expected_fee",
    [
        (1000, 11, 59, 0),
        (1000, 10, 0, 0),
    ],
)
def test_late_checkout_fee_before_boundary_unchanged(nightly_rate, hour, minute, expected_fee):
    """Verify that checkouts strictly before 12:00 PM continue to incur no fee."""
    fee = late_checkout_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, f"Expected 0 fee before 12:00, got {fee}"


@pytest.mark.parametrize(
    "nightly_rate, hour, minute, expected_fee",
    [
        (1000, 12, 1, 300),
        (500, 12, 1, 150),
    ],
)
def test_late_checkout_fee_after_boundary_unchanged(nightly_rate, hour, minute, expected_fee):
    """Verify that checkouts after 12:00 PM follow the standard tiered fee structure."""
    fee = late_checkout_fee(nightly_rate, hour, minute)
    assert fee == expected_fee, f"Expected tiered fee after 12:00, got {fee}"
