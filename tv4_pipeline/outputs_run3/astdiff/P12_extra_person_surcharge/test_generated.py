import pytest
from target import extra_person_surcharge


def test_child_under_six_is_free():
    """Verify that a child under 6 years old (age 4) incurs no surcharge."""
    adults_count = 2
    young_child_age_list = [4]
    number_of_nights = 1

    surcharge_amount = extra_person_surcharge(
        adults=adults_count,
        child_ages=young_child_age_list,
        nights=number_of_nights
    )

    assert surcharge_amount == 0, (
        f"Expected surcharge to be 0 for child under 6, but got {surcharge_amount}"
    )


def test_child_between_six_and_eleven_incurs_surcharge():
    """Verify that a child aged 6 to 11 (age 8) incurs the child surcharge."""
    adults_count = 2
    billable_child_age_list = [8]
    number_of_nights = 1
    expected_surcharge_per_night = 100000

    surcharge_amount = extra_person_surcharge(
        adults=adults_count,
        child_ages=billable_child_age_list,
        nights=number_of_nights
    )

    assert surcharge_amount == expected_surcharge_per_night, (
        f"Expected child surcharge of {expected_surcharge_per_night}, but got {surcharge_amount}"
    )


@pytest.mark.parametrize(
    "child_age_boundary, expected_surcharge",
    [
        (5, 0),
        (6, 100000),
    ],
)
def test_age_boundaries(child_age_boundary, expected_surcharge):
    """Verify exact age boundaries at 5 and 6 years old for child surcharges."""
    adults_count = 2
    number_of_nights = 1

    surcharge_amount = extra_person_surcharge(
        adults=adults_count,
        child_ages=[child_age_boundary],
        nights=number_of_nights
    )

    assert surcharge_amount == expected_surcharge, (
        f"Boundary check failed for age {child_age_boundary}: "
        f"expected {expected_surcharge}, got {surcharge_amount}"
    )


def test_unchanged_extra_adult_surcharge():
    """Verify that exceeding adult capacity continues to apply the adult surcharge correctly."""
    excessive_adults_count = 3
    no_children = []
    number_of_nights = 1
    expected_adult_surcharge = 200000

    surcharge_amount = extra_person_surcharge(
        adults=excessive_adults_count,
        child_ages=no_children,
        nights=number_of_nights
    )

    assert surcharge_amount == expected_adult_surcharge, (
        f"Expected adult surcharge of {expected_adult_surcharge}, but got {surcharge_amount}"
    )


def test_unchanged_nightly_multiplier():
    """Verify that the total surcharge correctly multiplies by the number of nights."""
    adults_count = 2
    billable_child_age_list = [8]
    number_of_nights = 3
    expected_total_surcharge = 300000

    surcharge_amount = extra_person_surcharge(
        adults=adults_count,
        child_ages=billable_child_age_list,
        nights=number_of_nights
    )

    assert surcharge_amount == expected_total_surcharge, (
        f"Expected total surcharge of {expected_total_surcharge} for 3 nights, but got {surcharge_amount}"
    )
