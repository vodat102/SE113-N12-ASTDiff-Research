import pytest
from target import extra_person_surcharge


@pytest.mark.parametrize(
    "adults, child_ages, nights, expected_surcharge",
    [
        (2, [5], 1, 0),
        (2, [8], 1, 100000),
        (2, [12], 1, 200000),
    ],
)
def test_behavior_contrast_scenarios(adults, child_ages, nights, expected_surcharge):
    surcharge = extra_person_surcharge(adults, child_ages, nights)
    assert surcharge == expected_surcharge, (
        f"Failed for adults={adults}, child_ages={child_ages}, nights={nights}. "
        f"Expected surcharge: {expected_surcharge}, but got: {surcharge}"
    )


def test_unchanged_behavior_under_six_free():
    BASE_ADULTS = 2
    YOUNG_CHILD_AGES = [3, 4, 5]
    SINGLE_NIGHT = 1
    EXPECTED_SURCHARGE = 0

    surcharge = extra_person_surcharge(BASE_ADULTS, YOUNG_CHILD_AGES, SINGLE_NIGHT)
    assert surcharge == EXPECTED_SURCHARGE, (
        f"Children strictly under 6 should remain free. Expected {EXPECTED_SURCHARGE}, got {surcharge}"
    )


def test_unchanged_behavior_night_multiplication():
    BASE_ADULTS = 2
    CHILD_AGE_IN_SURCHARGE_TIER = [8]
    THREE_NIGHTS = 3
    EXPECTED_SURCHARGE_PER_NIGHT = 100000
    TOTAL_EXPECTED_SURCHARGE = EXPECTED_SURCHARGE_PER_NIGHT * THREE_NIGHTS

    surcharge = extra_person_surcharge(BASE_ADULTS, CHILD_AGE_IN_SURCHARGE_TIER, THREE_NIGHTS)
    assert surcharge == TOTAL_EXPECTED_SURCHARGE, (
        f"Surcharge must scale linearly with nights. Expected {TOTAL_EXPECTED_SURCHARGE}, got {surcharge}"
    )
