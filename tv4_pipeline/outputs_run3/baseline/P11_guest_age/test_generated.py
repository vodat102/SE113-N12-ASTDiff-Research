import pytest
from target import guest_category, age_at, classify


def test_guest_category_infant_typical():
    # Age 3 -> INFANT (< 6)
    assert guest_category("2020-05-10", "2023-06-15") == "INFANT"


def test_guest_category_infant_newborn():
    # Age 0 -> INFANT
    assert guest_category("2023-06-15", "2023-06-15") == "INFANT"


def test_guest_category_infant_boundary_just_under_6():
    # Age 5, birthday has not occurred yet in check_in year -> 5 years old -> INFANT
    assert guest_category("2018-06-20", "2024-06-15") == "INFANT"


def test_guest_category_child_exact_6():
    # Age exactly 6 -> CHILD (6 <= age < 12)
    assert guest_category("2018-06-15", "2024-06-15") == "CHILD"


def test_guest_category_child_typical():
    # Age 9 -> CHILD
    assert guest_category("2014-01-01", "2023-06-15") == "CHILD"


def test_guest_category_child_boundary_just_under_12():
    # Age 11, birthday has not occurred yet in check_in year -> 11 years old -> CHILD
    assert guest_category("2012-06-20", "2024-06-15") == "CHILD"


def test_guest_category_adult_exact_12():
    # Age exactly 12 -> ADULT (age >= 12)
    assert guest_category("2012-06-15", "2024-06-15") == "ADULT"


def test_guest_category_adult_typical():
    # Age 30 -> ADULT
    assert guest_category("1993-05-10", "2023-06-15") == "ADULT"


def test_guest_category_birthday_edge_cases():
    # Check-in day is the day before the birthday (turns age N-1)
    # Born June 15, 2018. Check-in June 14, 2024. Age is 5 -> INFANT
    assert guest_category("2018-06-15", "2024-06-14") == "INFANT"

    # Check-in day is the exact birthday (turns age N)
    # Born June 15, 2018. Check-in June 15, 2024. Age is 6 -> CHILD
    assert guest_category("2018-06-15", "2024-06-15") == "CHILD"

    # Check-in day is the day after the birthday (turns age N)
    # Born June 15, 2018. Check-in June 16, 2024. Age is 6 -> CHILD
    assert guest_category("2018-06-15", "2024-06-16") == "CHILD"


def test_guest_category_leap_year():
    # Leap year birthday checking (Feb 29)
    # Born Feb 29, 2020. Check-in Feb 28, 2024 (before bday) -> age 3 -> INFANT
    assert guest_category("2020-02-29", "2024-02-28") == "INFANT"

    # Born Feb 29, 2020. Check-in Mar 1, 2024 (after bday) -> age 4 -> INFANT
    assert guest_category("2020-02-29", "2024-03-01") == "INFANT"
