from target import guest_category


def test_guest_category_infant_boundary():
    expected_category = "INFANT"
    actual_category = guest_category("2020-01-01", "2025-12-31")
    assert (
        actual_category == expected_category
    ), f"Expected {expected_category} for age under six, but got {actual_category}"


def test_guest_category_child_stable():
    expected_category = "CHILD"
    actual_category = guest_category("2015-01-01", "2025-12-31")
    assert (
        actual_category == expected_category
    ), f"Expected {expected_category} for age between six and eleven, but got {actual_category}"


def test_guest_category_adult_stable():
    expected_category = "ADULT"
    actual_category = guest_category("2010-01-01", "2025-12-31")
    assert (
        actual_category == expected_category
    ), f"Expected {expected_category} for age twelve and above, but got {actual_category}"
