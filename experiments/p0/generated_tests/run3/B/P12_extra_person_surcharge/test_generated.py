import pytest
from target import extra_person_surcharge


def test_extra_person_surcharge_stable_case():
    adults = 2
    child_ages = [3]
    nights = 1
    expected_surcharge = 0
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected {expected_surcharge} for a child under 6 with 2 adults and 1 night, but got {actual_surcharge}."


def test_extra_person_surcharge_boundary_case_child_age_six():
    adults = 2
    child_ages = [6]
    nights = 1
    expected_surcharge = 100000
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected {expected_surcharge} for a child of age 6 with 2 adults and 1 night, but got {actual_surcharge}."


def test_extra_person_surcharge_boundary_case_child_age_five():
    adults = 2
    child_ages = [5]
    nights = 1
    expected_surcharge = 0
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected {expected_surcharge} for a child of age 5 with 2 adults and 1 night, but got {actual_surcharge}."
