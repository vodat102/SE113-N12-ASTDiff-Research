from target import validate_nightly


def test_validate_nightly_boundary_case():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-31"
    expected_validity = True
    assert (
        validate_nightly(check_in_date, check_out_date) == expected_validity
    ), "A thirty-night stay should be valid under the updated nightly stay business rule."


def test_validate_nightly_stable_case():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-15"
    expected_validity = True
    assert (
        validate_nightly(check_in_date, check_out_date) == expected_validity
    ), "A fifteen-night stay should remain valid."


def test_validate_nightly_out_of_bounds_case():
    check_in_date = "2023-01-01"
    check_out_date = "2023-02-01"
    expected_validity = False
    assert (
        validate_nightly(check_in_date, check_out_date) == expected_validity
    ), "A thirty-one-night stay should exceed the maximum limit and be invalid."
