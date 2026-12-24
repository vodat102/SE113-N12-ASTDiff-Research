from target import extra_person_surcharge


def test_extra_person_surcharge_child_age_five_is_free():
    adults = 2
    child_ages = [5]
    nights = 1

    actual_fee = extra_person_surcharge(adults, child_ages, nights)

    expected_fee = 0
    assert actual_fee == expected_fee, (
        f"Expected children aged 5 to have a surcharge of {expected_fee}, "
        f"but got {actual_fee}"
    )


def test_extra_person_surcharge_child_age_eight_is_paid():
    adults = 2
    child_ages = [8]
    nights = 1

    actual_fee = extra_person_surcharge(adults, child_ages, nights)

    expected_fee = 100000
    assert actual_fee == expected_fee, (
        f"Expected children aged 8 to have a surcharge of {expected_fee}, "
        f"but got {actual_fee}"
    )


def test_extra_person_surcharge_adult_threshold_unchanged():
    adults = 3
    child_ages = []
    nights = 1

    actual_fee = extra_person_surcharge(adults, child_ages, nights)

    expected_fee = 200000
    assert actual_fee == expected_fee, (
        f"Expected 3 adults with 1 extra adult to have a surcharge of {expected_fee}, "
        f"but got {actual_fee}"
    )
