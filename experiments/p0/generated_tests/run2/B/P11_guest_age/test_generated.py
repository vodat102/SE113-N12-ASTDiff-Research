from target import guest_category


def test_guest_category_infant_boundary():
    dob = "2020-01-01"
    check_in = "2026-01-01"
    expected_category = "INFANT"

    actual_category = guest_category(dob, check_in)

    assert actual_category == expected_category, f"Expected {expected_category} for age 6 with birthday not yet reached, got {actual_category}"


def test_guest_category_child_stable():
    dob = "2015-06-01"
    check_in = "2026-01-01"
    expected_category = "CHILD"

    actual_category = guest_category(dob, check_in)

    assert actual_category == expected_category, f"Expected {expected_category} for age 10, got {actual_category}"


def test_guest_category_adult_boundary():
    dob = "2014-01-01"
    check_in = "2026-01-01"
    expected_category = "ADULT"

    actual_category = guest_category(dob, check_in)

    assert actual_category == expected_category, f"Expected {expected_category} for age 12, got {actual_category}"
