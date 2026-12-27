import pytest
from target import extra_person_surcharge

def test_extra_person_surcharge_stable_case():
    adults = 2
    child_ages = []
    nights = 1
    expected_surcharge = 0
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected {expected_surcharge} for standard occupancy, but got {actual_surcharge}"

def test_extra_person_surcharge_boundary_child_turning_adult():
    adults = 2
    child_ages = [12]
    nights = 1
    expected_surcharge = 200000
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected {expected_surcharge} when child age is 12 (adult equivalent), but got {actual_surcharge}"

def test_extra_person_surcharge_boundary_child_payable():
    adults = 2
    child_ages = [6]
    nights = 1
    expected_surcharge = 100000
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected {expected_surcharge} when child age is 6 (payable child), but got {actual_surcharge}"
