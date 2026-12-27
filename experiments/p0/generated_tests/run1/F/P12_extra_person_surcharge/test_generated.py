from target import extra_person_surcharge

def test_extra_person_surcharge_child_under_six_free():
    adults = 2
    child_ages = [4]
    nights = 1
    expected_surcharge = 0
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected children under 6 to incur no surcharge, but got {actual_surcharge}"

def test_extra_person_surcharge_child_boundary_age_six():
    adults = 2
    child_ages = [6]
    nights = 1
    expected_surcharge = 100000
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected children aged 6 to retain surcharge of {expected_surcharge}, but got {actual_surcharge}"

def test_extra_person_surcharge_stable_case_child_age_eight():
    adults = 2
    child_ages = [8]
    nights = 1
    expected_surcharge = 100000
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, f"Expected children aged 8 to retain stable surcharge of {expected_surcharge}, but got {actual_surcharge}"
