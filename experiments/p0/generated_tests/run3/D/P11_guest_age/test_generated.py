from target import guest_category


def test_guest_category_infant_boundary():
    dob = "2018-06-15"
    check_in = "2024-06-15"
    expected_category = "INFANT"
    
    actual_category = guest_category(dob, check_in)
    
    assert actual_category == expected_category, f"Expected {expected_category} for age boundary, got {actual_category}"


def test_guest_category_infant_stable():
    dob = "2020-01-01"
    check_in = "2024-06-15"
    expected_category = "INFANT"
    
    actual_category = guest_category(dob, check_in)
    
    assert actual_category == expected_category, f"Expected {expected_category} for stable infant age, got {actual_category}"


def test_guest_category_adult_stable():
    dob = "1990-05-10"
    check_in = "2024-06-15"
    expected_category = "ADULT"
    
    actual_category = guest_category(dob, check_in)
    
    assert actual_category == expected_category, f"Expected {expected_category} for stable adult age, got {actual_category}"
