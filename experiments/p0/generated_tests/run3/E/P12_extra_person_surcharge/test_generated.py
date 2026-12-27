from target import extra_person_surcharge

def test_extra_person_surcharge_child_under_six_free():
    adults = 2
    child_ages = [3]
    nights = 1
    expected_surcharge = 0
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected children under 6 to be free, but got {actual_surcharge}"

def test_extra_person_surcharge_child_boundary_age_six():
    adults = 2
    child_ages = [6]
    nights = 1
    expected_surcharge = 100000
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected child of age 6 to be charged 100000, but got {actual_surcharge}"

def test_extra_person_surcharge_stable_older_child():
    adults = 2
    child_ages = [8]
    nights = 1
    expected_surcharge = 100000
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected stable behavior for age 8 child, but got {actual_surcharge}"
