from target import guest_category, age_at, classify


def test_guest_category_infant_typical():
    # 3 years old
    assert guest_category("2020-05-10", "2023-05-10") == "INFANT"


def test_guest_category_infant_boundaries():
    # Exactly 0 years old (born today)
    assert guest_category("2023-05-10", "2023-05-10") == "INFANT"
    # Just under 6 years old (5 years, 364 days roughly, using month/day logic: 5 years old)
    assert guest_category("2017-05-11", "2023-05-10") == "INFANT"


def test_guest_category_child_boundaries():
    # Exactly 6 years old on check-in day
    assert guest_category("2017-05-10", "2023-05-10") == "CHILD"
    # 6 years old and 1 day
    assert guest_category("2017-05-09", "2023-05-10") == "CHILD"
    # Just under 12 years old (11 years old)
    assert guest_category("2011-05-11", "2023-05-10") == "CHILD"


def test_guest_category_adult_boundaries():
    # Exactly 12 years old on check-in day
    assert guest_category("2011-05-10", "2023-05-10") == "ADULT"
    # 12 years old and 1 day
    assert guest_category("2011-05-09", "2023-05-10") == "ADULT"
    # Typical adult age
    assert guest_category("1990-01-01", "2023-05-10") == "ADULT"


def test_guest_category_birthday_edge_cases():
    # Birthday has not occurred yet in the check-in year
    # Born 2011-05-11, check-in 2023-05-10 -> Turns 12 tomorrow, so currently 11 (CHILD)
    assert guest_category("2011-05-11", "2023-05-10") == "CHILD"

    # Birthday has occurred yesterday in the check-in year
    # Born 2011-05-09, check-in 2023-05-10 -> Turned 12 yesterday, so currently 12 (ADULT)
    assert guest_category("2011-05-09", "2023-05-10") == "ADULT"


def test_age_at_helper():
    assert age_at("2000-01-01", "2020-01-01") == 20
    assert age_at("2000-06-01", "2020-01-01") == 19


def test_classify_helper():
    assert classify(0) == "INFANT"
    assert classify(5) == "INFANT"
    assert classify(6) == "CHILD"
    assert classify(11) == "CHILD"
    assert classify(12) == "ADULT"
    assert classify(30) == "ADULT"
