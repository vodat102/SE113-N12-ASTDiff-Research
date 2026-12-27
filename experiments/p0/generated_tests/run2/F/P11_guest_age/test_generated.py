from target import guest_category


def test_guest_category_exact_birthday():
    dob = "2018-06-15"
    check_in = "2024-06-15"
    expected_category = "CHILD"
    actual_category = guest_category(dob, check_in)
    assert actual_category == expected_category, f"Expected {expected_category} for exact birthday, but got {actual_category}"


def test_guest_category_before_birthday():
    dob = "2018-06-16"
    check_in = "2024-06-15"
    expected_category = "INFANT"
    actual_category = guest_category(dob, check_in)
    assert actual_category == expected_category, f"Expected {expected_category} for check-in just before birthday, but got {actual_category}"


def test_guest_category_after_birthday():
    dob = "2018-06-14"
    check_in = "2024-06-15"
    expected_category = "CHILD"
    actual_category = guest_category(dob, check_in)
    assert actual_category == expected_category, f"Expected {expected_category} for check-in just after birthday, but got {actual_category}"
