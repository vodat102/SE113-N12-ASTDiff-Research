from target import guest_category


def test_guest_category_stable_case():
    dob = "2015-06-15"
    check_in = "2021-06-20"
    expected_category = "CHILD"
    actual_category = guest_category(dob, check_in)
    assert actual_category == expected_category, f"Expected {expected_category}, got {actual_category}"


def test_guest_category_birthday_not_yet_reached_boundary():
    dob = "2015-06-25"
    check_in = "2021-06-20"
    expected_category = "INFANT"
    actual_category = guest_category(dob, check_in)
    assert actual_category == expected_category, f"Expected {expected_category}, got {actual_category}"


def test_guest_category_older_child_birthday_not_yet_reached():
    dob = "2009-10-01"
    check_in = "2021-05-01"
    expected_category = "CHILD"
    actual_category = guest_category(dob, check_in)
    assert actual_category == expected_category, f"Expected {expected_category}, got {actual_category}"
