from target import extra_person_surcharge


def test_no_extra_adults_no_children():
    # 2 adults, 0 children -> base occupancy covered, 0 surcharge
    assert extra_person_surcharge(adults=2, child_ages=[], nights=3) == 0


def test_fewer_than_two_adults_no_children():
    # 1 adult, 0 children -> under base occupancy, 0 surcharge
    assert extra_person_surcharge(adults=1, child_ages=[], nights=2) == 0


def test_extra_adults_only():
    # 4 adults (2 extra), 0 children, 2 nights
    # 2 extra adults * 200,000 = 400,000 per night * 2 nights = 800,000
    assert extra_person_surcharge(adults=4, child_ages=[], nights=2) == 800000


def test_children_under_6_free():
    # 2 adults, child ages 2 and 4 (under 6, free), 1 night
    assert extra_person_surcharge(adults=2, child_ages=[2, 4], nights=1) == 0


def test_children_between_6_and_11():
    # 2 adults, child ages 6 and 11 (100,000 each), 3 nights
    # (0 + 2 * 100,000) * 3 = 600,000
    assert extra_person_surcharge(adults=2, child_ages=[6, 11], nights=3) == 600000


def test_child_age_12_counts_as_adult():
    # 2 adults, 1 child aged 12 (counts as adult), 1 night
    # total_adults = 2 + 1 = 3 -> 1 extra adult * 200,000 = 200,000
    assert extra_person_surcharge(adults=2, child_ages=[12], nights=1) == 200000


def test_mixed_ages_and_multiple_nights():
    # 1 adult, child ages: 3 (free), 8 (100,000), 12 (adult -> total_adults = 1 + 1 = 2, so 0 extra adults), 15 (adult -> total_adults = 2 + 1 = 3, so 1 extra adult)
    # total_adults = 1 (original) + 2 (from ages 12 and 15) = 3 adults
    # extra_adults = max(0, 3 - 2) = 1
    # children (6-11 range) = 1 (age 8)
    # Per night: (1 * 200,000) + (1 * 100,000) = 300,000
    # Over 4 nights: 300,000 * 4 = 1,200,000
    assert extra_person_surcharge(adults=1, child_ages=[3, 8, 12, 15], nights=4) == 1200000


def test_zero_nights():
    # Any calculation with 0 nights should return 0
    assert extra_person_surcharge(adults=5, child_ages=[6, 12, 15], nights=0) == 0


def test_boundary_age_5_and_6():
    # Age 5 is under 6 (free), Age 6 is 6-11 range (100,000)
    # 2 adults, child ages [5, 6], 1 night
    # children = 1 (age 6), extra_adults = 0
    # (0 + 1 * 100,000) * 1 = 100,000
    assert extra_person_surcharge(adults=2, child_ages=[5, 6], nights=1) == 100000


def test_boundary_age_11_and_12():
    # Age 11 is 6-11 range (100,000), Age 12 is 12+ (counts as adult)
    # 2 adults + 1 adult (age 12) = 3 total adults -> 1 extra adult
    # 1 child (age 11) -> 100,000
    # Per night: (1 * 200,000) + (1 * 100,000) = 300,000
    assert extra_person_surcharge(adults=2, child_ages=[11, 12], nights=1) == 300000
