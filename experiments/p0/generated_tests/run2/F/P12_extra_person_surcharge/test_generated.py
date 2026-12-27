from target import extra_person_surcharge

def test_extra_person_surcharge_child_under_six_free():
    adults = 2
    child_ages = [3]
    nights = 1
    expected_surcharge = 0
    
    result = extra_person_surcharge(adults, child_ages, nights)
    
    assert result == expected_surcharge, f"Expected child under 6 to incur no surcharge, but got {result}"

def test_extra_person_surcharge_child_boundary_age_six():
    adults = 2
    child_ages = [6]
    nights = 1
    expected_surcharge = 100000
    
    result = extra_person_surcharge(adults, child_ages, nights)
    
    assert result == expected_surcharge, f"Expected child at boundary age 6 to retain standard surcharge of {expected_surcharge}, but got {result}"

def test_extra_person_surcharge_stable_child_age_seven():
    adults = 2
    child_ages = [7]
    nights = 1
    expected_surcharge = 100000
    
    result = extra_person_surcharge(adults, child_ages, nights)
    
    assert result == expected_surcharge, f"Expected child aged 7 to retain stable surcharge of {expected_surcharge}, but got {result}"
