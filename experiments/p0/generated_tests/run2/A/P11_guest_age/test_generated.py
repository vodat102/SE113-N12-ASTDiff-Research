from target import guest_category


def test_guest_category_infant():
    expected_category = "INFANT"
    actual_category = guest_category("2020-01-01", "2025-01-01")
    assert actual_category == expected_category, f"Expected {expected_category}, but got {actual_category}"


def test_guest_category_child_boundary():
    expected_category = "CHILD"
    actual_category = guest_category("2019-01-01", "2025-01-01")
    assert actual_category == expected_category, f"Expected {expected_category}, but got {actual_category}"


def test_guest_category_adult_stable():
    expected_category = "ADULT"
    actual_category = guest_category("2010-01-01", "2025-01-01")
    assert actual_category == expected_category, f"Expected {expected_category}, but got {actual_category}"
