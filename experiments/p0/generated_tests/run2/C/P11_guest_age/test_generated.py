import pytest
from target import guest_category


def test_guest_category_infant():
    dob = "2020-01-01"
    check_in = "2024-01-01"
    expected_category = "INFANT"

    actual_category = guest_category(dob, check_in)

    assert actual_category == expected_category, f"Expected {expected_category}, got {actual_category}"


def test_guest_category_child_boundary():
    dob = "2012-06-01"
    check_in = "2024-06-01"
    expected_category = "CHILD"

    actual_category = guest_category(dob, check_in)

    assert actual_category == expected_category, f"Expected {expected_category}, got {actual_category}"


def test_guest_category_adult_stable():
    dob = "2000-01-01"
    check_in = "2024-01-01"
    expected_category = "ADULT"

    actual_category = guest_category(dob, check_in)

    assert actual_category == expected_category, f"Expected {expected_category}, got {actual_category}"
