import pytest
from target import extra_person_surcharge


@pytest.mark.parametrize(
    "adults, child_ages, nights, expected_surcharge",
    [
        (2, [3], 1, 0),
    ],
)
def test_toddler_under_six_is_free(adults, child_ages, nights, expected_surcharge):
    """Verify that toddlers under 6 years old do not incur a child surcharge."""
    # Arrange / Act
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)

    # Assert
    assert actual_surcharge == expected_surcharge, (
        f"Expected surcharge for toddler under 6 to be {expected_surcharge}, "
        f"but got {actual_surcharge}."
    )


@pytest.mark.parametrize(
    "adults, child_ages, nights, expected_surcharge",
    [
        (2, [8], 1, 100000),
    ],
)
def test_older_child_incurs_surcharge(adults, child_ages, nights, expected_surcharge):
    """Verify that children aged 6 to 11 incur the 100,000 per night child surcharge."""
    # Arrange / Act
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)

    # Assert
    assert actual_surcharge == expected_surcharge, (
        f"Expected surcharge for child aged 6-11 to be {expected_surcharge}, "
        f"but got {actual_surcharge}."
    )


@pytest.mark.parametrize(
    "adults, child_ages, nights, expected_surcharge",
    [
        (2, [5], 1, 0),
        (2, [6], 1, 100000),
    ],
)
def test_age_boundary_six_years_old(adults, child_ages, nights, expected_surcharge):
    """Verify the exact boundary at age 6 where surcharge transitions from free to chargeable."""
    # Arrange / Act
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)

    # Assert
    assert actual_surcharge == expected_surcharge, (
        f"Age boundary test failed for child age {child_ages[0]}: "
        f"expected {expected_surcharge}, got {actual_surcharge}."
    )


@pytest.mark.parametrize(
    "adults, child_ages, nights, expected_surcharge",
    [
        (3, [], 2, 200000),
        (2, [12], 1, 100000),
    ],
)
def test_unchanged_behavior_adults_and_teenagers(adults, child_ages, nights, expected_surcharge):
    """Verify that adults and teenagers aged 12 and above continue to be correctly counted."""
    # Arrange / Act
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)

    # Assert
    assert actual_surcharge == expected_surcharge, (
        f"Unchanged behavior calculation failed: "
        f"expected {expected_surcharge}, got {actual_surcharge}."
    )
