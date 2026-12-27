from target import valid_password


def test_valid_password_boundary_too_short():
    short_password = "a" * 7
    expected_valid = False
    assert (
        valid_password(short_password) == expected_valid
    ), "A password shorter than eight characters must be considered invalid."


def test_valid_password_boundary_minimum_length():
    min_password = "a" * 8
    expected_valid = True
    assert (
        valid_password(min_password) == expected_valid
    ), "A password of exactly eight characters must be considered valid."


def test_valid_password_stable_case():
    stable_password = "a" * 10
    expected_valid = True
    assert (
        valid_password(stable_password) == expected_valid
    ), "A password within the length constraints must be considered valid."
