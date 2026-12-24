from target import guest_category


def test_guest_category_before_birthday_in_check_in_year():
    dob = "2018-06-15"
    check_in = "2024-06-10"
    expected_category = "CHILD"

    actual_category = guest_category(dob, check_in)

    assert (
        actual_category == expected_category
    ), f"Expected guest category to be {expected_category} for check-in before birthday, but got {actual_category}"


def test_guest_category_after_birthday_in_check_in_year():
    dob = "2018-06-15"
    check_in = "2024-06-20"
    expected_category = "ADULT"

    actual_category = guest_category(dob, check_in)

    assert (
        actual_category == expected_category
    ), f"Expected guest category to be {expected_category} for check-in after birthday, but got {actual_category}"
