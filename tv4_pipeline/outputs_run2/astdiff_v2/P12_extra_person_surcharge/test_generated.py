from target import extra_person_surcharge


def test_extra_person_surcharge_under_six_free():
    adults = 2
    child_ages = [4]
    nights = 1
    expected_surcharge = 0

    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)

    assert actual_surcharge == expected_surcharge, (
        f"Expected children under 6 to incur 0 surcharge, but got {actual_surcharge}"
    )


def test_extra_person_surcharge_six_to_eleven_incurs_fee():
    adults = 2
    child_ages = [8]
    nights = 1
    expected_surcharge = 100000

    actual_surcharge = extra_person_surcharge(adults, child_ages, nights)

    assert actual_surcharge == expected_surcharge, (
        f"Expected children aged 6-11 to incur 100000 surcharge, but got {actual_surcharge}"
    )
