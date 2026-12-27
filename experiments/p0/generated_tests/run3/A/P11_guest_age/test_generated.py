from target import guest_category


def test_guest_category_infant():
    expected_category = "INFANT"
    actual_category = guest_category("2020-01-01", "2025-01-01")
    assert actual_category == expected_category, f"Expected {expected_category}, got {actual_category}"


def test_guest_category_boundary_child():
    expected_category = "CHILD"
    actual_category = guest_category("2019-01-01", "2025-01-01")
    assert actual_category == expected_category, f"Expected {expected_category}, got {actual_category}"


def test_guest_category_adult():
    expected_category = "ADULT"
    actual_category = guest_category("2010-01-01", "2025-01-01")
    assert actual_category == expected_category, f"Expected {expected_category}, got {actual_category}"
