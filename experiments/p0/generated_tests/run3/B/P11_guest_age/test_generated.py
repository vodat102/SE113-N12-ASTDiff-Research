from target import guest_category


def test_guest_category_infant_boundary():
    dob = "2020-01-01"
    check_in = "2026-01-01"
    expected_category = "INFANT"

    actual_category = guest_category(dob, check_in)

    assert (
        actual_category == expected_category
    ), f"Expected age 6 boundary without birthday passed to be classified as {expected_category}, got {actual_category}"


def test_guest_category_child_stable():
    dob = "2015-06-01"
    check_in = "2026-01-01"
    expected_category = "CHILD"

    actual_category = guest_category(dob, check_in)

    assert (
        actual_category == expected_category
    ), f"Expected stable child age to be classified as {expected_category}, got {actual_category}"


def test_guest_category_adult_stable():
    dob = "2010-01-01"
    check_in = "2026-01-01"
    expected_category = "ADULT"

    actual_category = guest_category(dob, check_in)

    assert (
        actual_category == expected_category
    ), f"Expected stable adult age to be classified as {expected_category}, got {actual_category}"
