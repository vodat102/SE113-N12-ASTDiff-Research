from target import extra_person_surcharge


def test_extra_person_surcharge_under_six_child_free():
    adults = 1
    child_ages = [5]
    nights = 1
    expected_surcharge = 0

    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)

    assert actual_surcharge == expected_surcharge, (
        f"Expected surcharge for under-6 child to be {expected_surcharge}, but got {actual_surcharge}"
    )


def test_extra_person_surcharge_age_six_boundary_charged():
    adults = 1
    child_ages = [6]
    nights = 1
    expected_surcharge = 100000

    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)

    assert actual_surcharge == expected_surcharge, (
        f"Expected surcharge for age 6 boundary child to be {expected_surcharge}, but got {actual_surcharge}"
    )


def test_extra_person_surcharge_stable_adult_and_child():
    adults = 2
    child_ages = [12]
    nights = 1
    expected_surcharge = 200000

    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)

    assert actual_surcharge == expected_surcharge, (
        f"Expected surcharge for 2 adults and 1 12-year-old child to be {expected_surcharge}, but got {actual_surcharge}"
    )
