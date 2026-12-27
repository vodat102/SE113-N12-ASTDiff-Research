from target import guest_category


def test_guest_category_before_birthday():
    expected_category = "INFANT"
    actual_category = guest_category("2018-06-16", "2024-06-15")
    assert actual_category == expected_category, f"Expected {expected_category}, got {actual_category}"


def test_guest_category_on_exact_birthday():
    expected_category = "CHILD"
    actual_category = guest_category("2018-06-15", "2024-06-15")
    assert actual_category == expected_category, f"Expected {expected_category}, got {actual_category}"


def test_guest_category_after_birthday():
    expected_category = "CHILD"
    actual_category = guest_category("2018-06-14", "2024-06-15")
    assert actual_category == expected_category, f"Expected {expected_category}, got {actual_category}"
