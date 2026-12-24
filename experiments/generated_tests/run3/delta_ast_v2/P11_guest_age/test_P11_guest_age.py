from target import guest_category


def test_guest_category_birthday_not_occurred_yet_returns_infant():
    dob_value = "2018-06-15"
    check_in_value = "2024-06-10"
    expected_category = "INFANT"

    actual_category = guest_category(dob_value, check_in_value)

    assert (
        actual_category == expected_category
    ), f"Expected guest category to be {expected_category} when birthday has not occurred yet by check-in date, but got {actual_category}."


def test_guest_category_birthday_already_passed_returns_child():
    dob_value = "2018-06-15"
    check_in_value = "2024-06-20"
    expected_category = "CHILD"

    actual_category = guest_category(dob_value, check_in_value)

    assert (
        actual_category == expected_category
    ), f"Expected guest category to remain {expected_category} when birthday has already passed by check-in date, but got {actual_category}."
