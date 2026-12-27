from target import extra_person_surcharge


def test_extra_person_surcharge_child_under_six_free():
    adults = 2
    child_ages = [5]
    nights = 1
    
    expected_surcharge = 0
    
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, (
        f"Expected children under 6 to be free yielding {expected_surcharge}, "
        f"but got {actual_surcharge}"
    )


def test_extra_person_surcharge_child_age_boundary_six_surcharge():
    adults = 2
    child_ages = [6]
    nights = 1
    
    expected_surcharge = 100000
    
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, (
        f"Expected child at boundary age 6 to incur surcharge yielding {expected_surcharge}, "
        f"but got {actual_surcharge}"
    )


def test_extra_person_surcharge_stable_child_age_eight():
    adults = 2
    child_ages = [8]
    nights = 1
    
    expected_surcharge = 100000
    
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, (
        f"Expected stable child age 8 surcharge to be {expected_surcharge}, "
        f"but got {actual_surcharge}"
    )
