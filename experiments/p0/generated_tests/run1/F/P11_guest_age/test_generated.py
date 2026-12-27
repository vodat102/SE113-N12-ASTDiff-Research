from target import guest_category


def test_guest_category_day_before_birthday_boundary():
    dob = "2018-06-15"
    check_in = "2024-06-10"
    expected_category = "INFANT"
    
    actual_category = guest_category(dob, check_in)
    
    assert actual_category == expected_category, f"Expected {expected_category} for check-in just before birthday, but got {actual_category}"


def test_guest_category_exact_birthday_stable():
    dob = "2018-06-15"
    check_in = "2024-06-15"
    expected_category = "CHILD"
    
    actual_category = guest_category(dob, check_in)
    
    assert actual_category == expected_category, f"Expected {expected_category} for check-in on the exact birthday, but got {actual_category}"


def test_guest_category_after_birthday_stable():
    dob = "2018-06-15"
    check_in = "2024-06-20"
    expected_category = "CHILD"
    
    actual_category = guest_category(dob, check_in)
    
    assert actual_category == expected_category, f"Expected {expected_category} for check-in after the birthday, but got {actual_category}"
