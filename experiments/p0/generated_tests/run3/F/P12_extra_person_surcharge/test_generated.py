from target import extra_person_surcharge

def test_extra_person_surcharge_young_child_exempt():
    adults = 2
    child_ages = [3]
    nights = 1
    expected_surcharge = 0
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected young child surcharge of {expected_surcharge}, but got {actual_surcharge}"

def test_extra_person_surcharge_boundary_child_charged():
    adults = 2
    child_ages = [6]
    nights = 1
    expected_surcharge = 100000
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected boundary age child surcharge of {expected_surcharge}, but got {actual_surcharge}"

def test_extra_person_surcharge_stable_child_charged():
    adults = 2
    child_ages = [8]
    nights = 1
    expected_surcharge = 100000
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected stable child surcharge of {expected_surcharge}, but got {actual_surcharge}"
