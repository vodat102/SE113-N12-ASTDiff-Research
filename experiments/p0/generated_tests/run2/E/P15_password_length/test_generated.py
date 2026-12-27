from target import valid_password


def test_valid_password_boundary_length():
    short_password = "abcdefg"
    expected_result = False
    assert (
        valid_password(short_password) == expected_result
    ), "A password with length 7 should fail validation."


def test_valid_password_stable_valid():
    valid_length_password = "abcdefgh"
    expected_result = True
    assert (
        valid_password(valid_length_password) == expected_result
    ), "A standard password of length 8 without whitespace should pass validation."


def test_valid_password_whitespace_preservation():
    padded_password = "   123456   "
    expected_result = True
    assert (
        valid_password(padded_password) == expected_result
    ), "Passwords with leading and trailing whitespace are no longer stripped, so length 12 should pass."
