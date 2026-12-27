from target import guest_category


def test_guest_category_day_before_birthday():
    dob = "2018-06-15"
    check_in = "2024-06-14"
    expected_category = "INFANT"

    actual_category = guest_category(dob, check_in)

    assert actual_category == expected_category, (
        f"Expected category {expected_category!r} for dob {dob!r} and check_in {check_in!r}, "
        f"but got {actual_category!r}"
    )


def test_guest_category_exact_birthday():
    dob = "2018-06-15"
    check_in = "2024-06-15"
    expected_category = "CHILD"

    actual_category = guest_category(dob, check_in)

    assert actual_category == expected_category, (
        f"Expected category {expected_category!r} for dob {dob!r} and check_in {check_in!r}, "
        f"but got {actual_category!r}"
    )


def test_guest_category_after_birthday():
    dob = "2018-06-15"
    check_in = "2024-06-20"
    expected_category = "CHILD"

    actual_category = guest_category(dob, check_in)

    assert actual_category == expected_category, (
        f"Expected category {expected_category!r} for dob {dob!r} and check_in {check_in!r}, "
        f"but got {actual_category!r}"
    )
