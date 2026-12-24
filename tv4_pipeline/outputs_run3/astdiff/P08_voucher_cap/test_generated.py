import pytest
from target import voucher_discount


def test_percentage_discount_exceeds_max_discount_is_capped():
    """Ensure percentage discount is strictly limited to max_discount when it exceeds the ceiling."""
    room_charge = 200000
    voucher_kind = "PERCENT"
    discount_percentage = 20
    maximum_allowed_discount = 30000
    expected_capped_discount = 30000

    actual_discount = voucher_discount(
        room_charge=room_charge,
        kind=voucher_kind,
        value=discount_percentage,
        max_discount=maximum_allowed_discount,
    )

    assert (
        actual_discount == expected_capped_discount
    ), "The percentage discount should have been capped at the max_discount limit."


def test_percentage_discount_below_max_discount_remains_unchanged():
    """Ensure percentage discount remains at the calculated value when it is below the max_discount ceiling."""
    room_charge = 200000
    voucher_kind = "PERCENT"
    discount_percentage = 10
    maximum_allowed_discount = 30000
    expected_calculated_discount = 20000

    actual_discount = voucher_discount(
        room_charge=room_charge,
        kind=voucher_kind,
        value=discount_percentage,
        max_discount=maximum_allowed_discount,
    )

    assert (
        actual_discount == expected_calculated_discount
    ), "The percentage discount should not be modified when it is less than max_discount."


def test_fixed_amount_voucher_ignores_max_discount():
    """Ensure fixed-amount vouchers return the raw value unmodified by the max_discount parameter."""
    room_charge = 200000
    voucher_kind = "FIXED"
    fixed_discount_value = 50000
    maximum_allowed_discount = 30000
    expected_discount = 50000

    actual_discount = voucher_discount(
        room_charge=room_charge,
        kind=voucher_kind,
        value=fixed_discount_value,
        max_discount=maximum_allowed_discount,
    )

    assert (
        actual_discount == expected_discount
    ), "Fixed amount vouchers must return the raw value unaffected by max_discount."


def test_discount_cannot_exceed_room_charge():
    """Ensure the final safety guard limits the discount to the room charge regardless of voucher parameters."""
    room_charge = 50000
    voucher_kind = "FIXED"
    fixed_discount_value = 70000
    maximum_allowed_discount = None
    expected_capped_discount = 50000

    actual_discount = voucher_discount(
        room_charge=room_charge,
        kind=voucher_kind,
        value=fixed_discount_value,
        max_discount=maximum_allowed_discount,
    )

    assert (
        actual_discount == expected_capped_discount
    ), "The discount must never exceed the total room charge."
