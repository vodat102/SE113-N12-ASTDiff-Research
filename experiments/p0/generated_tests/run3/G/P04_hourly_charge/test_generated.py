import pytest
from target import hourly_charge


@pytest.mark.parametrize(
    "nightly_rate, hours, expected",
    [
        (1000, 3, 300),
        (1000, 8, 800),
        (1000, 11, 1100),
    ],
)
def test_hourly_charge(nightly_rate, hours, expected):
    assert hourly_charge(nightly_rate, hours) == expected
