from target import extra_person_surcharge
import pytest


@pytest.mark.parametrize(
    "adults, child_ages, nights, expected",
    [
        (2, [4], 1, 0),
        (2, [6], 1, 100000),
        (2, [8], 1, 100000),
    ],
)
def test_extra_person_surcharge(adults, child_ages, nights, expected):
    assert extra_person_surcharge(adults, child_ages, nights) == expected
