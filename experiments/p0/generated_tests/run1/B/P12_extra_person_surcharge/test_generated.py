import pytest
from target import extra_person_surcharge


def test_extra_person_surcharge_child_age_under_six_is_free():
    adults = 1
    child_ages = [5]
    nights = 1
    expected_surcharge = 0
    result = extra_person_surcharge(adults, child_ages, nights)
    assert result == expected_surcharge, "Children under 6 should be free and not incur any surcharge"


def test_extra_person_surcharge_child_age_boundary_six_incurs_fee():
    adults = 1
    child_ages = [6]
    nights = 1
    expected_surcharge = 100000
    result = extra_person_surcharge(adults, child_ages, nights)
    assert result == expected_surcharge, "Children aged 6 should incur the 100,000 per night surcharge"


def test_extra_person_surcharge_stable_adult_and_child():
    adults = 2
    child_ages = [12]
    nights = 2
    expected_surcharge = 400000
    result = extra_person_surcharge(adults, child_ages, nights)
    assert result == expected_surcharge, "One adult-equivalent child (12+) with 2 base adults and 2 nights should result in 400,000 surcharge"
