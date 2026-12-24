from target import extra_person_surcharge


def test_no_extra_persons():
    # 2 adults, no children, any number of nights -> surcharge should be 0
    assert extra_person_surcharge(adults=2, child_ages=[], nights=3) == 0
    assert extra_person_surcharge(adults=1, child_ages=[], nights=5) == 0


def test_extra_adults_only():
    # 3 adults (1 extra), no children, 2 nights -> 1 * 200,000 * 2 = 400,000
    assert extra_person_surcharge(adults=3, child_ages=[], nights=2) == 400,000

    # 4 adults (2 extra), no children, 1 night -> 2 * 200,000 * 1 = 400,000
    assert extra_person_surcharge(adults=4, child_ages=[], nights=1) == 400,000


def test_children_categorization_under_6():
    # Children under 6 are free (age 0 to 5)
    assert extra_person_surcharge(adults=2, child_ages=[0, 3, 5], nights=4) == 0


def test_children_categorization_6_to_11():
    # Children aged 6 to 11 cost 100,000/night
    # 2 children in this range, 2 nights -> 2 * 100,000 * 2 = 400,000
    assert extra_person_surcharge(adults=2, child_ages=[6, 11], nights=2) == 400000


def test_children_categorization_12_and_above():
    # Children aged 12+ count as adults (200,000/night)
    # 2 adults + 1 child age 12 -> total adults = 3 (1 extra adult), 2 nights -> 1 * 200,000 * 2 = 400,000
    assert extra_person_surcharge(adults=2, child_ages=[12], nights=2) == 400000


def test_mixed_ages_and_groups():
    # Adults: 2
    # Child ages: [4 (free), 9 (100k), 15 (adult -> total_adults becomes 3)]
    # Total adults = 3 -> extra adults = 1
    # Children (6-11) = 1
    # Nights = 3
    # Calculation: (1 * 200,000 + 1 * 100,000) * 3 = 300,000 * 3 = 900,000
    assert extra_person_surcharge(adults=2, child_ages=[4, 9, 15], nights=3) == 900000


def test_zero_nights():
    # Any surcharge multiplied by 0 nights should be 0
    assert extra_person_surcharge(adults=5, child_ages=[6, 12, 15], nights=0) == 0


def test_boundary_exact_two_adults():
    # Exactly 2 adults threshold boundary
    assert extra_person_surcharge(adults=2, child_ages=[], nights=5) == 0


def test_single_adult():
    # 1 adult is below the 2-adult threshold, should result in 0 extra adult surcharge
    assert extra_person_surcharge(adults=1, child_ages=[], nights=3) == 0
