from target import extra_person_surcharge

def test_extra_person_surcharge_child_under_six_free():
    expected_surcharge = 0
    actual_surcharge = extra_person_surcharge(adults=1, child_ages=[3], nights=1)
    assert actual_surcharge == expected_surcharge, f"Expected {expected_surcharge}, but got {actual_surcharge}"

def test_extra_person_surcharge_child_age_six_boundary():
    expected_surcharge = 100000
    actual_surcharge = extra_person_surcharge(adults=1, child_ages=[6], nights=1)
    assert actual_surcharge == expected_surcharge, f"Expected {expected_surcharge}, but got {actual_surcharge}"

def test_extra_person_surcharge_stable_adult_and_older_child():
    expected_surcharge = 300000
    actual_surcharge = extra_person_surcharge(adults=1, child_ages=[12], nights=1)
    assert actual_surcharge == expected_surcharge, f"Expected {expected_surcharge}, but got {actual_surcharge}"
