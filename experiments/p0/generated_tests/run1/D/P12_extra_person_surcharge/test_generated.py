from target import extra_person_surcharge

def test_extra_person_surcharge_under_six_child_free():
    adults = 2
    child_ages = [5]
    nights = 1
    expected_surcharge = 0
    result = extra_person_surcharge(adults, child_ages, nights)
    assert result == expected_surcharge, "Children under six should be free and not incur a surcharge"

def test_extra_person_surcharge_boundary_child_six():
    adults = 2
    child_ages = [6]
    nights = 1
    expected_surcharge = 100000
    result = extra_person_surcharge(adults, child_ages, nights)
    assert result == expected_surcharge, "A child at the boundary age of six should incur the child surcharge"

def test_extra_person_surcharge_stable_adult_twelve():
    adults = 2
    child_ages = [12]
    nights = 1
    expected_surcharge = 200000
    result = extra_person_surcharge(adults, child_ages, nights)
    assert result == expected_surcharge, "A child aged twelve or older should count as an adult and incur the adult surcharge"
