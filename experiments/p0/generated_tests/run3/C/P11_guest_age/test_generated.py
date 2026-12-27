import pytest
from target import guest_category


def test_guest_category_infant_boundary():
    dob = "2018-06-15"
    check_in = "2024-06-15"
    expected_category = "INFANT"
    
    actual_category = guest_category(dob, check_in)
    
    assert actual_category == expected_category, f"Expected {expected_category} for age 6 boundary check-in, got {actual_category}"


def test_guest_category_child_stable():
    dob = "2015-01-01"
    check_in = "2024-06-15"
    expected_category = "CHILD"
    
    actual_category = guest_category(dob, check_in)
    
    assert actual_category == expected_category, f"Expected {expected_category} for a stable child age, got {actual_category}"


def test_guest_category_adult_stable():
    dob = "2010-01-01"
    check_in = "2024-06-15"
    expected_category = "ADULT"
    
    actual_category = guest_category(dob, check_in)
    
    assert actual_category == expected_category, f"Expected {expected_category} for a stable adult age, got {actual_category}"
