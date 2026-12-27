from target import extra_person_surcharge

def test_extra_person_surcharge_child_under_six_is_free():
    adults = 2
    child_ages = [5]
    nights = 1
    expected_surcharge = 0
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, "Children under six should be free and not incur a surcharge."

def test_extra_person_surcharge_child_age_six_boundary():
    adults = 2
    child_ages = [6]
    nights = 1
    expected_surcharge = 100000
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, "Children aged six should be counted as chargeable children."

def test_extra_person_surcharge_stable_case():
    adults = 2
    child_ages = [3]
    nights = 2
    expected_surcharge = 0
    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert actual_surcharge == expected_surcharge, "Standard stay with under-six child and base adults should have no surcharge."
