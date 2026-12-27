from target import hourly_charge
import pytest

@pytest.mark.parametrize(
    "nightly_rate, hours, expected",
    [
        (1000, 3, 300),   # Unchanged base tier boundary (hours = 3)
        (1000, 4, 400),   # After behavior for first extra hour (ratio 40)
        (1000, 12, 1200), # After behavior exceeding old cap (ratio 120)
    ],
)
def test_hourly_charge(nightly_rate, hours, expected):
    assert hourly_charge(nightly_rate, hours) == expected
