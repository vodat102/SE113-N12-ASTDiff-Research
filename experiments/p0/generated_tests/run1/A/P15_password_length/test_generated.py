from target import valid_password


def test_valid_password_stable_case():
    expected_is_valid = True
    actual_is_valid = valid_password("StandardPassword123")
    assert (
        actual_is_valid == expected_is_valid
    ), "Expected a standard-length password to be valid."


def test_valid_password_lower_boundary_case():
    expected_is_valid = True
    actual_is_valid = valid_password("12345678")
    assert (
        actual_is_valid == expected_is_valid
    ), "Expected a password with length at the lower boundary to be valid."


def test_valid_password_upper_boundary_case():
    expected_is_valid = True
    actual_is_valid = valid_password(
        "A" * 64
    )
    assert (
        actual_is_valid == expected_is_valid
    ), "Expected a password with length at the upper boundary to be valid."
