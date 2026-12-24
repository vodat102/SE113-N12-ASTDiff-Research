from target import extra_person_surcharge
import pytest


def test_no_extra_adults_no_children():
    # Base case: 2 adults, 0 children, 1 night -> 0 surcharge
    assert extra_person_surcharge(adults=2, child_ages=[], nights=1) == 0


def test_fewer_than_two_adults_no_children():
    # 1 adult, 0 children -> effectively 1 adult (below the threshold of 2)
    assert extra_person_surcharge(adults=1, child_ages=[], nights=3) == 0


def test_extra_adults_only():
    # 4 adults, 0 children, 2 nights -> 2 extra adults
    # Calculation: (2 extra adults * 200,000) * 2 nights = 800,000
    assert extra_person_surcharge(adults=4, child_ages=[], nights=2) == 800,000


def test_infant_children_under_6():
    # 2 adults, 2 children under 6 (ages 2 and 4), 3 nights
    # Children under 6 are free (0 surcharge)
    assert extra_person_surcharge(adults=2, child_ages=[2, 4], nights=3) == 0


def test_chargeable_children_ages_6_to_11():
    # 2 adults, 2 children aged 6 and 11, 1 night
    # Children ages 6-11 cost 100,000 each per night
    # Calculation: (2 * 100,000) * 1 = 200,000
    assert extra_person_surcharge(adults=2, child_ages=[6, 11], nights=1) == 200,000


def test_teen_children_age_12_and_above():
    # 1 adult, 2 children aged 12 and 15 (counted as adults: total adults = 1 + 2 = 3)
    # Extra adults = max(0, 3 - 2) = 1 extra adult
    # Calculation: (1 extra adult * 200,000) * 2 nights = 400,000
    assert extra_person_surcharge(adults=1, child_ages=[12, 15], nights=2) == 400,000


def test_mixed_ages_and_multiple_nights():
    # Adults: 2
    # Child ages: [3, 8, 13]
    # - Age 3: < 6 (Free)
    # - Age 8: 6-11 (1 child counts towards children count)
    # - Age 13: >= 12 (1 child counts as adult, total_adults = 2 + 1 = 3)
    # Total adults = 3 -> Extra adults = 3 - 2 = 1
    # Children = 1
    # Nights = 4
    # Calculation: (1 * 200,000 + 1 * 100,000) * 4 = 300,000 * 4 = 1,200,000
    assert extra_person_surcharge(adults=2, child_ages=[3, 8, 13], nights=4) == 1,200,000


def test_boundary_age_5_and_6():
    # Age 5 is free, Age 6 is chargeable
    # Adults: 2, Nights: 1
    # Calculation: (0 extra adults * 200,000 + 1 child * 100,000) * 1 = 100,000
    assert extra_person_surcharge(adults=2, child_ages=[5, 6], nights=1) == 100,000


def test_boundary_age_11_and_12():
    # Age 11 is chargeable child, Age 12 counts as adult
    # Adults: 1
    # Child ages: [11, 12] -> child_ages=[11] (children += 1), adult_ages=[12] (total_adults = 1 + 1 = 2)
    # Extra adults = max(0, 2 - 2) = 0
    # Children = 1 (age 11)
    # Nights: 2
    # Calculation: (0 * 200,000 + 1 * 100,000) * 2 = 200,000
    assert extra_person_surcharge(adults=1, child_ages=[11, 12], nights=2) == 200,000


def test_zero_nights():
    # 5 adults, 0 children, 0 nights -> should always be 0
    assert extra_person_surcharge(adults=5, child_ages=[15, 16], nights=0) == 0
