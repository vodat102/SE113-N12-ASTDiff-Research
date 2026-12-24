import pytest
from target import guest_category


@pytest.mark.parametrize(
    "dob, check_in, expected_category",
    [
        ("2018-06-15", "2024-06-01", "INFANT"),
    ],
)
def test_guest_category_birthday_not_yet_reached_in_check_in_year(dob, check_in, expected_category):
    """Test that a guest whose birthday has not yet occurred in the check-in year

    is correctly categorized using the precise age (e.g., age 5 instead of 6).
    """
    category = guest_category(dob, check_in)
    assert category == expected_category, (
        f"Expected category '{expected_category}' for DOB {dob} and check-in {check_in}, "
        f"but got '{category}'."
    )


@pytest.mark.parametrize(
    "dob, check_in, expected_category",
    [
        ("2018-06-15", "2024-06-15", "ADULT"),
    ],
)
def test_guest_category_birthday_exact_anniversary_in_check_in_year(dob, check_in, expected_category):
    """Test that a guest whose birthday falls exactly on the check-in date

    is correctly categorized based on the full completed years.
    """
    category = guest_category(dob, check_in)
    assert category == expected_category, (
        f"Expected category '{expected_category}' for DOB {dob} and check-in {check_in}, "
        f"but got '{category}'."
    )


@pytest.mark.parametrize(
    "dob, check_in, expected_category",
    [
        ("2015-06-20", "2024-06-15", "CHILD"),
        ("2010-01-01", "2024-06-01", "ADULT"),
    ],
)
def test_guest_category_unchanged_behavior_post_birthday_check_ins(dob, check_in, expected_category):
    """Test that check-in dates occurring on or after the birth month and day

    continue to yield correct categories identical to standard year-subtraction logic.
    """
    category = guest_category(dob, check_in)
    assert category == expected_category, (
        f"Expected category '{expected_category}' for DOB {dob} and check-in {check_in}, "
        f"but got '{category}'."
    )
