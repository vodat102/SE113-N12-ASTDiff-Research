from target import guest_category


def test_guest_category_infant_boundary():
    dob = "2020-01-01"
    check_in = "2026-01-01"
    expected_category = "INFANT"
    
    actual_category = guest_category(dob, check_in)
    
    assert actual_category == expected_category, f"Expected {expected_category} for age boundary, but got {actual_category}"


def test_guest_category_stable_adult():
    dob = "1990-05-15"
    check_in = "2024-06-01"
    expected_category = "ADULT"
    
    actual_category = guest_category(dob, check_in)
    
    assert actual_category == expected_category, f"Expected {expected_category} for stable adult case, but got {actual_category}"


def test_guest_category_child():
    dob = "2015-06-01"
    check_in = "2024-06-01"
    expected_category = "CHILD"
    
    actual_category = guest_category(dob, check_in)
    
    assert actual_category == expected_category, f"Expected {expected_category} for child case, but got {actual_category}"
