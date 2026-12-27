from target import extra_person_surcharge
import pytest

def test_extra_person_surcharge_boundary_child_age_six():
    expected_surcharge = 100000
    actual_surcharge = extra_person_surcharge(2, [6], 1)
    assert actual_surcharge == expected_surcharge, f"Expected child of age 6 to be billed as 100000 for 1 night, but got {actual_surcharge}"

def test_extra_person_surcharge_stable_free_child_under_six():
    expected_surcharge = 0
    actual_surcharge = extra_person_surcharge(2, [5], 1)
    assert actual_surcharge == expected_surcharge, f"Expected child under 6 to be free, but got {actual_surcharge}"

def test_extra_person_surcharge_stable_adult_threshold():
    expected_surcharge = 0
    actual_surcharge = extra_person_surcharge(2, [], 1)
    assert actual_surcharge == expected_surcharge, f"Expected 2 adults for 1 night to incur no surcharge, but got {actual_surcharge}"
