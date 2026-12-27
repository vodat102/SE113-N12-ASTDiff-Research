from target import valid_password


def test_valid_password_boundary_too_short():
    short_password = "a" * 7
    is_valid = valid_password(short_password)
    expected_valid = False
    assert is_valid == expected_valid, "A password with length below the lower bound should be invalid."


def test_valid_password_boundary_minimum():
    min_password = "a" * 8
    is_valid = valid_password(min_password)
    expected_valid = True
    assert is_valid == expected_valid, "A password with length equal to the lower bound should be valid."


def test_valid_password_stable_case():
    stable_password = "a" * 10 + " "
    is_valid = valid_password(stable_password)
    expected_valid = True
    assert is_valid == expected_valid, "A password with leading or trailing whitespace should now be counted in its length."
