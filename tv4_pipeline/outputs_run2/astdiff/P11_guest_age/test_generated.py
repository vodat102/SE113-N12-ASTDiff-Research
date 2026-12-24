import pytest
from target import guest_category


@pytest.mark.parametrize(
    "dob, check_in, expected_category",
    [
        (
            "2015-10-10",
            "2021-05-01",
            "INFANT",
        ),
    ],
)
def test_guest_category_birthday_not_yet_reached_in_check_in_year(
    dob, check_in, expected_category
):
    result = guest_category(dob, check_in)
    assert (
        result == expected_category
    ), f"Expected guest category '{expected_category}' for DOB '{dob}' and check-in '{check_in}', but got '{result}'."


@pytest.mark.parametrize(
    "dob, check_in, expected_category",
    [
        (
            "2015-05-01",
            "2021-05-01",
            "CHILD",
        ),
    ],
)
def test_guest_category_birthday_exactly_on_check_in_date(
    dob, check_in, expected_category
):
    result = guest_category(dob, check_in)
    assert (
        result == expected_category
    ), f"Expected guest category '{expected_category}' for DOB '{dob}' and check-in '{check_in}', but got '{result}'."


@pytest.mark.parametrize(
    "dob, check_in, expected_category",
    [
        (
            "2015-01-01",
            "2021-05-01",
            "CHILD",
        ),
    ],
)
def test_guest_category_birthday_already_passed_in_check_in_year(
    dob, check_in, expected_category
):
    result = guest_category(dob, check_in)
    assert (
        result == expected_category
    ), f"Expected guest category '{expected_category}' for DOB '{dob}' and check-in '{check_in}', but got '{result}'."
