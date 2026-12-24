import pytest
from target import guest_category


def test_guest_category_birthday_not_reached_in_check_in_year():
    """Verify that when the birthday has not been reached yet in the check-in year,

    the age is calculated accurately (decremented by 1) and mapped to the correct
    category ('INFANT' instead of 'CHILD').
    """
    date_of_birth = "2018-06-15"
    check_in_date = "2024-05-10"

    category = guest_category(dob=date_of_birth, check_in=check_in_date)

    assert (
        category == "INFANT"
    ), f"Expected 'INFANT' for dob {date_of_birth} and check-in {check_in_date}, but got {category}"


def test_guest_category_exact_birthday_on_check_in():
    """Verify that when the check-in date is the exact birthday,

    the age is calculated precisely and mapped to the correct category ('CHILD').
    """
    date_of_birth = "2018-06-15"
    check_in_date = "2024-06-15"

    category = guest_category(dob=date_of_birth, check_in=check_in_date)

    assert (
        category == "CHILD"
    ), f"Expected 'CHILD' for dob {date_of_birth} and check-in {check_in_date}, but got {category}"


def test_guest_category_birthday_already_passed_in_check_in_year():
    """Verify unchanged behavior when the birthday has already passed in the check-in year."""
    date_of_birth = "2018-06-15"
    check_in_date = "2024-08-20"

    category = guest_category(dob=date_of_birth, check_in=check_in_date)

    assert (
        category == "CHILD"
    ), f"Expected 'CHILD' for dob {date_of_birth} and check-in {check_in_date}, but got {category}"


def test_guest_category_adult_classification():
    """Verify unchanged behavior for adult classification when age is 12 or older."""
    date_of_birth = "2010-01-01"
    check_in_date = "2024-06-15"

    category = guest_category(dob=date_of_birth, check_in=check_in_date)

    assert (
        category == "ADULT"
    ), f"Expected 'ADULT' for dob {date_of_birth} and check-in {check_in_date}, but got {category}"
