from target import guest_category


def test_guest_category_birthday_not_occurred_yet_infant():
    dob = "2018-06-15"
    check_in = "2024-06-10"
    expected_category = "INFANT"

    actual_category = guest_category(dob, check_in)

    assert (
        actual_category == expected_category
    ), f"Expected guest category to be '{expected_category}' when birthday has not occurred yet, but got '{actual_category}'."


def test_guest_category_birthday_has_occurred_unchanged():
    dob = "2018-06-15"
    check_in = "2024-06-15"
    expected_category = "CHILD"

    actual_category = guest_category(dob, check_in)

    assert (
        actual_category == expected_category
    ), f"Expected guest category to remain '{expected_category}' on the birthday, but got '{actual_category}'."
