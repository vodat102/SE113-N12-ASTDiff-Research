from target import guest_category


def test_guest_category_infant_boundary():
    dob = "2020-01-01"
    check_in = "2026-01-01"
    expected_category = "INFANT"

    actual_category = guest_category(dob, check_in)

    assert actual_category == expected_category, f"Expected {expected_category} for age boundary, got {actual_category}"


def test_guest_category_child_stable():
    dob = "2015-01-01"
    check_in = "2026-01-01"
    expected_category = "CHILD"

    actual_category = guest_category(dob, check_in)

    assert actual_category == expected_category, f"Expected {expected_category} for stable child age, got {actual_category}"


def test_guest_category_adult_stable():
    dob = "2010-01-01"
    check_in = "2026-01-01"
    expected_category = "ADULT"

    actual_category = guest_category(dob, check_in)

    assert actual_category == expected_category, f"Expected {expected_category} for stable adult age, got {actual_category}"
