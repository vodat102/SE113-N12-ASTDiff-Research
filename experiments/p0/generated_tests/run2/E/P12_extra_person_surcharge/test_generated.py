from target import extra_person_surcharge

def test_extra_person_surcharge_child_under_six_free():
    adults = 2
    child_ages = [3]
    nights = 1
    expected_surcharge = 0
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected children under 6 to be free, got {actual_surcharge}"

def test_extra_person_surcharge_child_at_boundary_age_six():
    adults = 2
    child_ages = [6]
    nights = 1
    expected_surcharge = 100000
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected child at boundary age 6 to incur surcharge, got {actual_surcharge}"

def test_extra_person_surcharge_child_stable_tier():
    adults = 2
    child_ages = [7]
    nights = 1
    expected_surcharge = 100000
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected stable child surcharge for age 7, got {actual_surcharge}"
