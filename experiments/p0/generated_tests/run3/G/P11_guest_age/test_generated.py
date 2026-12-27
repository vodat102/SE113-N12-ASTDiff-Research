from target import guest_category


def test_guest_category_stable_case():
    # Birthday has passed in the check-in year (June 15 vs June 20)
    assert guest_category("2015-06-15", "2021-06-20") == "CHILD"


def test_guest_category_birthday_not_yet_passed():
    # Birthday has not yet passed in the check-in year (June 25 vs June 20)
    assert guest_category("2015-06-25", "2021-06-20") == "INFANT"


def test_guest_category_boundary_exact_birthday():
    # Exact birthday boundary case where check-in month and day match date of birth
    assert guest_category("2015-06-15", "2021-06-15") == "CHILD"
