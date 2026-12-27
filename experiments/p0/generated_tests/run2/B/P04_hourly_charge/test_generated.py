from target import hourly_charge
import pytest

@pytest.mark.parametrize(
    "nightly_rate, hours, expected",
    [
        (100000, 3, 30000),
        (100000, 4, 30000),
        (100000, 5, 30000),
    ],
)
def test_hourly_charge(nightly_rate, hours, expected):
    actual = hourly_charge(nightly_rate, hours)
    assert actual == expected, f"Expected hourly charge for nightly_rate={nightly_rate} and hours={hours} to be {expected}, but got {actual}"
