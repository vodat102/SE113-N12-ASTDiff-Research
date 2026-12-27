from target import validate_nightly
import pytest


@pytest.mark.parametrize(
    "check_in, check_out, expected",
    [
        ("2023-01-01", "2023-01-29", True),
        ("2023-01-01", "2023-01-31", True),
        ("2023-01-01", "2023-02-01", False),
    ],
)
def test_validate_nightly(check_in, check_out, expected):
    assert validate_nightly(check_in, check_out) == expected
