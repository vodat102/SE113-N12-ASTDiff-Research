from target import extra_person_surcharge


def test_child_age_5_is_free():
    adults = 2
    child_ages = [5]
    nights = 1
    expected_surcharge = 0

    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)

    assert (
        actual_surcharge == expected_surcharge
    ), f"Expected surcharge for age 5 child to be {expected_surcharge}, but got {actual_surcharge}"


def test_child_age_6_is_paid():
    adults = 2
    child_ages = [6]
    nights = 1
    expected_surcharge = 100000

    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)

    assert (
        actual_surcharge == expected_surcharge
    ), f"Expected surcharge for age 6 child to be {expected_surcharge}, but got {actual_surcharge}"
