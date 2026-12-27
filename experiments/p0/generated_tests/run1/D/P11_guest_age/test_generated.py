from target import guest_category


def test_guest_category_infant_boundary():
    dob = "2018-06-01"
    check_in = "2024-06-01"
    expected_category = "INFANT"
    assert guest_category(dob, check_in) == expected_category, "Expected age of 6 before birthday subtraction to be classified as INFANT under current naive year subtraction behavior."


def test_guest_category_child_stable():
    dob = "2015-01-01"
    check_in = "2024-06-01"
    expected_category = "CHILD"
    assert guest_category(dob, check_in) == expected_category, "Expected an age safely within the child range to be classified as CHILD."


def test_guest_category_adult_boundary():
    dob = "2012-06-01"
    check_in = "2024-06-01"
    expected_category = "CHILD"
    assert guest_category(dob, check_in) == expected_category, "Expected age of 12 before birthday subtraction to be classified as CHILD under current naive year subtraction behavior."
