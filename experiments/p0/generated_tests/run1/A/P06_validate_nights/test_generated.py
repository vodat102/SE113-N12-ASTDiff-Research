import pytest
from target import validate_nightly


def test_validate_nightly_below_minimum_boundary():
    check_in = "2023-10-01"
    check_out = "2023-10-01"
    expected_validity = False
    
    actual_validity = validate_nightly(check_in, check_out)
    
    assert actual_validity == expected_validity, "A zero-night stay should fail nightly validation."


def test_validate_nightly_minimum_boundary():
    check_in = "2023-10-01"
    check_out = "2023-10-02"
    expected_validity = True
    
    actual_validity = validate_nightly(check_in, check_out)
    
    assert actual_validity == expected_validity, "A one-night stay should pass nightly validation."


def test_validate_nightly_stable_case():
    check_in = "2023-10-01"
    check_out = "2023-10-06"
    expected_validity = True
    
    actual_validity = validate_nightly(check_in, check_out)
    
    assert actual_validity == expected_validity, "A five-night stay should pass nightly validation."
