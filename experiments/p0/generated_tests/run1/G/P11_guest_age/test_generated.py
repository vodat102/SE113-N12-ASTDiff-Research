from target import guest_category


def test_guest_category_day_before_birthday():
    # Boundary case: Check-in is one day before the birthday, reducing age and crossing threshold
    assert guest_category("2018-06-15", "2024-06-14") == "INFANT"


def test_guest_category_exact_birthday():
    # Stable case: Exact birthday match, preserving the raw year difference
    assert guest_category("2018-06-15", "2024-06-15") == "CHILD"


def test_guest_category_birthday_passed():
    # Stable case: Birthday has already passed in the check-in year
    assert guest_category("2018-06-15", "2024-06-20") == "CHILD"
