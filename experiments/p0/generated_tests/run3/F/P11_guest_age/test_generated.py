from target import guest_category


def test_guest_category_stable_case():
    dob = "2015-06-15"
    check_in = "2021-06-20"
    expected_category = "CHILD"
    
    result = guest_category(dob, check_in)
    
    assert result == expected_category, f"Expected guest category to be {expected_category!r} when birthday has passed in the check-in year, but got {result!r}"


def test_guest_category_birthday_not_yet_occurred():
    dob = "2015-06-25"
    check_in = "2021-06-20"
    expected_category = "INFANT"
    
    result = guest_category(dob, check_in)
    
    assert result == expected_category, f"Expected guest category to be {expected_category!r} when birthday has not yet occurred in the check-in year, but got {result!r}"


def test_guest_category_boundary_exact_birthday():
    dob = "2015-06-15"
    check_in = "2021-06-15"
    expected_category = "CHILD"
    
    result = guest_category(dob, check_in)
    
    assert result == expected_category, f"Expected guest category to be {expected_category!r} on the exact birthday boundary, but got {result!r}"
