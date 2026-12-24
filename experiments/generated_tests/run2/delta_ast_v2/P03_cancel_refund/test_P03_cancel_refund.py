from target import calc_refund


def test_calc_refund_updated_generous_window():
    """Verify that cancellations made between 12 and 24 hours receive a 50% refund (Discriminator)."""
    deposit_paid = 100_000
    hours_left = 15
    expected_refund = 50_000

    actual_refund = calc_refund(deposit_paid=deposit_paid, hours_left=hours_left)

    assert (
        actual_refund == expected_refund
    ), f"Expected {expected_refund} for {hours_left} hours left, but got {actual_refund}"


def test_calc_refund_unchanged_full_refund():
    """Verify that cancellations made 24 hours or more in advance still receive a 100% refund."""
    deposit_paid = 100_000
    hours_left = 24
    expected_refund = 100_000

    actual_refund = calc_refund(deposit_paid=deposit_paid, hours_left=hours_left)

    assert (
        actual_refund == expected_refund
    ), f"Expected {expected_refund} for {hours_left} hours left, but got {actual_refund}"
