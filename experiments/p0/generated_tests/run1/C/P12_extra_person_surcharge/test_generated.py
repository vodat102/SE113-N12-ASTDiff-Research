from target import extra_person_surcharge

def test_extra_person_surcharge_under_six_child_free():
    adults = 1
    child_ages = [5]
    nights = 1
    expected_surcharge = 0
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected under-six child to be free, but got {actual_surcharge}"

def test_extra_person_surcharge_boundary_age_six():
    adults = 1
    child_ages = [6]
    nights = 1
    expected_surcharge = 100000
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected age 6 child surcharge to be {expected_surcharge}, but got {actual_surcharge}"

def test_extra_person_surcharge_stable_adult():
    adults = 3
    child_ages = []
    nights = 1
    expected_surcharge = 200000
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected stable adult extra surcharge to be {expected_surcharge}, but got {actual_surcharge}"
