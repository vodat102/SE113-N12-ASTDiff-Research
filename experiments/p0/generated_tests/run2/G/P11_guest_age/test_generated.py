from target import guest_category


def test_guest_category_exact_birthday():
    assert guest_category("2018-06-15", "2024-06-15") == "CHILD"


def test_guest_category_before_birthday():
    assert guest_category("2018-06-16", "2024-06-15") == "INFANT"


def test_guest_category_after_birthday():
    assert guest_category("2018-06-14", "2024-06-15") == "CHILD"
